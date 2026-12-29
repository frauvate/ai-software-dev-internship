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
