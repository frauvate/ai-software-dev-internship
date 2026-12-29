# Task API Report

## AI-Assisted Software Development Internship

**Week 7 – Web Development with FastAPI: REST API with SQLite**

---

# Objective

The objective of this project was to build a working REST API that is connected to a SQLite database. It makes the task manager from Week 6 available to other programs through HTTP.

---

# Project Structure

```text
src/week-7/
├── fastapi_practice.py   # First practice application
├── api_demo.py           # Example client
└── task_api/
    ├── __init__.py       # Marks the folder as a package
    ├── main.py           # Routes and error handling
    ├── models.py         # Pydantic models
    ├── database.py       # Database operations
    └── schema.sql        # Tables and constraints
```

The path of a request through the application:

```text
Client -> Uvicorn -> Route -> Pydantic validation -> Database function -> SQLite
```

---

# Endpoints

| Method | Address | Purpose | Success | Possible Errors |
| ------ | ------- | ------- | ------- | --------------- |
| `GET` | `/tasks` | List and filter tasks | `200` | `422` |
| `POST` | `/tasks` | Create a task | `201` | `409`, `422` |
| `GET` | `/tasks/{task_id}` | Read one task | `200` | `404`, `422` |
| `PUT` | `/tasks/{task_id}` | Replace the editable values | `200` | `404`, `409`, `422` |
| `DELETE` | `/tasks/{task_id}` | Delete a task | `204` | `404`, `422` |
| `POST` | `/tasks/{task_id}/review` | Record a human review | `200` | `404`, `422` |
| `POST` | `/tasks/{task_id}/complete` | Complete a task | `200` | `404`, `409`, `422` |
| `GET` | `/progress` | Show the progress of every week | `200` | – |

`GET /tasks` supports the query parameters `week`, `done`, `limit`, and `offset`.

Reviewing and completing are separate actions, because each of them follows its own rule. They are not simple changes of a value.

---

# Implementation

## Routes

Location: `src/week-7/task_api/main.py`

```python
# main.py
"""FastAPI application with the routes of the task API."""

import sqlite3
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Path, Query, Response, status
from fastapi.responses import JSONResponse

from . import database as db
from .models import ErrorMessage, Task, TaskInput, WeekProgress

MAX_INTEGER = 2 ** 63 - 1  # Largest integer supported by SQLite

NOT_FOUND = {404: {"model": ErrorMessage, "description": "Task not found"}}
CONFLICT = {409: {"model": ErrorMessage, "description": "Rule violated"}}

Connection = Annotated[sqlite3.Connection, Depends(db.get_connection)]
TaskId = Annotated[int, Path(ge=1, le=MAX_INTEGER)]


@asynccontextmanager
async def lifespan(app):
    """Prepare the database when the application starts."""
    db.create_tables()
    yield


app = FastAPI(
    title="Internship Task API",
    description="Manage tasks of the 8-week internship program.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(db.TaskNotFoundError)
def handle_not_found(request, error):
    """Convert a missing task into a 404 response."""
    return JSONResponse({"detail": "task not found"}, status_code=404)


@app.exception_handler(db.TaskConflictError)
def handle_conflict(request, error):
    """Convert a broken database rule into a 409 response."""
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.get("/tasks", response_model=list[Task], tags=["tasks"])
def list_tasks(
    connection: Connection,
    week: Annotated[int | None, Query(ge=1, le=8)] = None,
    done: bool | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0, le=MAX_INTEGER)] = 0,
):
    """Return tasks, optionally filtered by week and status."""
    rows = db.list_tasks(connection, week, done, limit, offset)
    return [dict(row) for row in rows]


@app.post(
    "/tasks",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    responses=CONFLICT,
    tags=["tasks"],
)
def create_task(task: TaskInput, connection: Connection, response: Response):
    """Create a task."""
    created = dict(db.create_task(connection, task.model_dump()))
    response.headers["Location"] = f"/tasks/{created['id']}"
    return created


@app.get(
    "/tasks/{task_id}",
    response_model=Task,
    responses=NOT_FOUND,
    tags=["tasks"],
)
def read_task(task_id: TaskId, connection: Connection):
    """Return one task."""
    return dict(db.get_task(connection, task_id))


@app.put(
    "/tasks/{task_id}",
    response_model=Task,
    responses=NOT_FOUND | CONFLICT,
    tags=["tasks"],
)
def replace_task(task_id: TaskId, task: TaskInput, connection: Connection):
    """Replace the editable values of a task."""
    return dict(db.replace_task(connection, task_id, task.model_dump()))


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=NOT_FOUND,
    tags=["tasks"],
)
def delete_task(task_id: TaskId, connection: Connection):
    """Delete a task."""
    db.delete_task(connection, task_id)


@app.post(
    "/tasks/{task_id}/review",
    response_model=Task,
    responses=NOT_FOUND,
    tags=["workflow"],
)
def review_task(task_id: TaskId, connection: Connection):
    """Record that a person has reviewed the task."""
    return dict(db.review_task(connection, task_id))


@app.post(
    "/tasks/{task_id}/complete",
    response_model=Task,
    responses=NOT_FOUND | CONFLICT,
    tags=["workflow"],
)
def complete_task(task_id: TaskId, connection: Connection):
    """Complete a task. AI-assisted work must be reviewed first."""
    return dict(db.complete_task(connection, task_id))


@app.get("/progress", response_model=list[WeekProgress], tags=["progress"])
def read_progress(connection: Connection):
    """Return the progress of every week."""
    return [dict(row) for row in db.progress_by_week(connection)]
```

* **Dependency injection:** `Depends(db.get_connection)` opens a connection before a route runs and closes it afterwards. The routes do not need to repeat this code.
* **Lifespan:** The tables are created once when the application starts.
* **Exception handlers:** The database code raises normal Python exceptions. The handlers convert them into HTTP responses in one place.
* **Normal functions:** The routes use `def` instead of `async def`, because `sqlite3` blocks while it is working. FastAPI runs such functions in separate threads.

## Database Access

Location: `src/week-7/task_api/database.py`

```python
# database.py
"""Database access for the task API, based on the Week 6 project."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path

BASE_DIR = Path(__file__).parent
SCHEMA_FILE = BASE_DIR / "schema.sql"
DEFAULT_DATABASE = BASE_DIR.parent / "output" / "tasks.db"

TASK_COLUMNS = (
    "id, title, week_id AS week, type, file_name, ai_model, reviewed, done"
)

# Readable messages for the rules defined in schema.sql
CONSTRAINT_MESSAGES = {
    "UNIQUE constraint": "a task with this title already exists",
    "review_required": "AI-assisted work needs a human review first",
}


class TaskNotFoundError(Exception):
    """Raised when a task ID does not exist."""


class TaskConflictError(Exception):
    """Raised when a change breaks a rule of the database."""


def connect():
    """Open the database selected by the TASKS_DATABASE variable."""
    path = Path(os.getenv("TASKS_DATABASE", DEFAULT_DATABASE))
    path.parent.mkdir(parents=True, exist_ok=True)
    # FastAPI may use different threads during one request. This is safe
    # because every request has its own connection.
    connection = sqlite3.connect(path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    """Create the tables if they do not exist."""
    with closing(connect()) as connection:
        connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))


def get_connection():
    """Provide a connection for one request and close it afterwards."""
    with closing(connect()) as connection:
        yield connection


def _write(connection, sql, parameters):
    """Run one statement in a transaction and return the cursor."""
    try:
        with connection:
            return connection.execute(sql, parameters)
    except sqlite3.IntegrityError as error:
        for name, message in CONSTRAINT_MESSAGES.items():
            if name in str(error):
                raise TaskConflictError(message) from error
        raise


def _write_to_task(connection, sql, parameters):
    """Run a statement for one task and check that the task exists."""
    if _write(connection, sql, parameters).rowcount == 0:
        raise TaskNotFoundError


def get_task(connection, task_id):
    """Return one task."""
    task = connection.execute(
        f"SELECT {TASK_COLUMNS} FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    if task is None:
        raise TaskNotFoundError
    return task


def list_tasks(connection, week, done, limit, offset):
    """Return tasks that match the filters."""
    return connection.execute(
        f"SELECT {TASK_COLUMNS} FROM tasks "
        "WHERE (:week IS NULL OR week_id = :week) "
        "AND (:done IS NULL OR done = :done) "
        "ORDER BY week_id, id LIMIT :limit OFFSET :offset",
        {"week": week, "done": done, "limit": limit, "offset": offset},
    ).fetchall()


def create_task(connection, values):
    """Insert a task and return it."""
    cursor = _write(
        connection,
        "INSERT INTO tasks (title, week_id, type, file_name, ai_model) "
        "VALUES (:title, :week, :type, :file_name, :ai_model)",
        values,
    )
    return get_task(connection, cursor.lastrowid)


def replace_task(connection, task_id, values):
    """
    Replace the editable values of a task and return it.

    Changing the AI model removes the review, because it applied to the
    earlier version of the work.
    """
    _write_to_task(
        connection,
        "UPDATE tasks SET title = :title, week_id = :week, type = :type, "
        "file_name = :file_name, ai_model = :ai_model, "
        "reviewed = CASE WHEN ai_model IS :ai_model THEN reviewed ELSE 0 END "
        "WHERE id = :id",
        {**values, "id": task_id},
    )
    return get_task(connection, task_id)


def review_task(connection, task_id):
    """Record a human review and return the task."""
    _write_to_task(
        connection, "UPDATE tasks SET reviewed = 1 WHERE id = ?", (task_id,)
    )
    return get_task(connection, task_id)


def complete_task(connection, task_id):
    """Mark a task as done and return it."""
    _write_to_task(
        connection, "UPDATE tasks SET done = 1 WHERE id = ?", (task_id,)
    )
    return get_task(connection, task_id)


def delete_task(connection, task_id):
    """Delete a task."""
    _write_to_task(connection, "DELETE FROM tasks WHERE id = ?", (task_id,))


def progress_by_week(connection):
    """Return the number of completed and total tasks for every week."""
    return connection.execute(
        "SELECT weeks.id AS week, weeks.topic, COUNT(tasks.id) AS total, "
        "COALESCE(SUM(tasks.done), 0) AS completed "
        "FROM weeks LEFT JOIN tasks ON tasks.week_id = weeks.id "
        "GROUP BY weeks.id ORDER BY weeks.id"
    ).fetchall()
```

The code is based on Week 6, with these changes:

* Each request uses its own connection.
* Functions that change a task return its new state.
* Lists can be divided into pages with `limit` and `offset`.
* Changing the AI model removes an earlier review, because the review applied to different work.
* `AUTOINCREMENT` in the schema prevents the ID of a deleted task from being used again.

The f-strings contain only the constant `TASK_COLUMNS`. All values from the client are passed as parameters.

The data models are explained in the data validation report.

---

# Running the API

Install the dependencies and start the server from the repository root:

```bash
python -m pip install -r requirements.txt
python -m uvicorn task_api.main:app --app-dir src/week-7 --reload
```

The API is available at `http://127.0.0.1:8000`. Its data is stored in `src/week-7/output/tasks.db`, which is ignored by Git.

## Swagger UI

The interactive documentation at `http://127.0.0.1:8000/docs` shows all endpoints and models. A request can be sent with **Try it out** and **Execute**.

![Swagger UI of the Internship Task API](images/swagger-ui.png)

## Example Client

The script `src/week-7/api_demo.py` sends requests to the running server:

```python
# api_demo.py
"""Send example requests to the running task API."""

import sys

import requests

BASE_URL = "http://127.0.0.1:8000"


def call(method, path, body=None):
    """Send a request, print the result, and return the response."""
    response = requests.request(method, BASE_URL + path, json=body, timeout=5)
    print(f"{method} {path} -> {response.status_code}")
    if response.content:
        print(f"  {response.json()}")
    return response


def main():
    """Create, review, complete, and delete one task."""
    task = {
        "title": "API demonstration",
        "week": 7,
        "ai_model": "claude-opus-5",
    }
    created = call("POST", "/tasks", task)
    if created.status_code != 201:
        sys.exit("The demonstration task could not be created")
    path = created.headers["Location"]

    call("POST", "/tasks", task)  # The title already exists
    call("POST", f"{path}/complete")  # The review is missing
    call("POST", f"{path}/review")
    call("POST", f"{path}/complete")
    call("GET", "/tasks?week=7&done=true")
    call("POST", "/tasks", {"title": "Invalid week", "week": 9})
    call("DELETE", path)
    call("GET", path)


if __name__ == "__main__":
    try:
        main()
    except requests.ConnectionError:
        sys.exit("Error: start the API before running this script")
```

It is started in a second terminal:

```bash
python src/week-7/api_demo.py
```

Output with a new database:

```text
POST /tasks -> 201
  {'id': 1, 'title': 'API demonstration', 'week': 7, 'type': 'code', 'file_name': None, 'ai_model': 'claude-opus-5', 'reviewed': False, 'done': False}
POST /tasks -> 409
  {'detail': 'a task with this title already exists'}
POST /tasks/1/complete -> 409
  {'detail': 'AI-assisted work needs a human review first'}
POST /tasks/1/review -> 200
  {'id': 1, 'title': 'API demonstration', 'week': 7, 'type': 'code', 'file_name': None, 'ai_model': 'claude-opus-5', 'reviewed': True, 'done': False}
POST /tasks/1/complete -> 200
  {'id': 1, 'title': 'API demonstration', 'week': 7, 'type': 'code', 'file_name': None, 'ai_model': 'claude-opus-5', 'reviewed': True, 'done': True}
GET /tasks?week=7&done=true -> 200
  [{'id': 1, 'title': 'API demonstration', 'week': 7, 'type': 'code', 'file_name': None, 'ai_model': 'claude-opus-5', 'reviewed': True, 'done': True}]
POST /tasks -> 422
  {'detail': [{'type': 'less_than_equal', 'loc': ['body', 'week'], 'msg': 'Input should be less than or equal to 8', 'input': 9, 'ctx': {'le': 8}}]}
DELETE /tasks/1 -> 204
GET /tasks/1 -> 404
  {'detail': 'task not found'}
```

The error responses are part of the demonstration: a duplicate title, a missing review, an invalid week, and a deleted task.

---

# Test Results

The API was tested on a running Uvicorn server with a temporary database. Permanent automated tests are part of Week 8.

| Case | Expected Result | Result |
| ---- | --------------- | ------ |
| Create, read, replace, and delete a task | `201`, `200`, `200`, `204` | Passed |
| Filter by week and status, and use pages | Matching tasks | Passed |
| Duplicate title | `409` | Passed |
| Complete AI-assisted work without a review | `409` | Passed |
| Change the AI model of a reviewed task | Review is removed | Passed |
| Change the AI model of a completed task | `409`, task stays unchanged | Passed |
| Invalid week, type, empty title, or unknown field | `422` | Passed |
| Invalid JSON | `422` | Passed |
| Unknown ID in every endpoint | `404` | Passed |
| Title that contains SQL code | Stored as normal text | Passed |
| 60 tasks created with up to 20 simultaneous requests | All tasks are saved | Passed |
| Text with an invalid Unicode character (`\ud800`) | `422` | **Failed with `500`** |

In the failed case, no data is saved. The input is rejected, but FastAPI includes it in the error message and cannot convert it to JSON. Normal clients do not send such characters. A custom handler for validation errors could solve this in the capstone project.

---

# Limitations

* The API has no authentication, so it should be used only on the local computer.
* SQLite allows one write operation at a time, which limits the number of simultaneous users.
* The API does not yet use an AI model itself.

---

# Learning Outcomes

This activity covered the following skills:

* Designing endpoints for a resource.
* Connecting FastAPI routes to a SQLite database.
* Managing connections with dependency injection.
* Converting application errors into suitable status codes.
* Testing an API with Swagger UI and a Python client.

---

# Conclusion

The project combined the topics of the previous weeks: Python functions, data modeling, SQL, and HTTP. The layers have separate responsibilities, so the database rules from Week 6 could be reused with few changes. The API is a suitable starting point for the capstone project in Week 8.

---

# References

* [FastAPI: Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/)
* [FastAPI: Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/)
* [FastAPI: Lifespan Events](https://fastapi.tiangolo.com/advanced/events/)
* [Uvicorn Documentation](https://www.uvicorn.org/)
