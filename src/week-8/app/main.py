# main.py
"""FastAPI application with the web page and the routes of the API."""

import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path as FilePath
from typing import Annotated

from fastapi import (
    Body, Depends, FastAPI, Path, Query, Response, status
)
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import ai
from . import database as db
from .models import (
    ErrorMessage, Step, StepInput, StepStatus, Suggestions, Task, TaskInput,
    WeekProgress,
)

STATIC_DIR = FilePath(__file__).parent / "static"

MAX_INTEGER = 2 ** 63 - 1  # Largest integer supported by SQLite

NOT_FOUND = {404: {"model": ErrorMessage, "description": "Not found"}}
CONFLICT = {409: {"model": ErrorMessage, "description": "Rule violated"}}
AI_ERRORS = {
    502: {"model": ErrorMessage, "description": "No usable AI answer"},
    503: {"model": ErrorMessage, "description": "AI is not configured"},
}

Connection = Annotated[sqlite3.Connection, Depends(db.get_connection)]
TaskId = Annotated[int, Path(ge=1, le=MAX_INTEGER)]


@asynccontextmanager
async def lifespan(app):
    """Prepare the database when the application starts."""
    db.create_tables()
    yield


app = FastAPI(
    title="Internship Task Assistant",
    description="Manage internship tasks with optional AI suggestions.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.exception_handler(db.NotFoundError)
def handle_not_found(request, error):
    """Convert a missing task or step into a 404 response."""
    return JSONResponse({"detail": str(error)}, status_code=404)


@app.exception_handler(db.ConflictError)
def handle_conflict(request, error):
    """Convert a broken database rule into a 409 response."""
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.exception_handler(ai.AIError)
def handle_ai_error(request, error):
    """Convert an AI problem into a 502 or 503 response."""
    return JSONResponse({"detail": str(error)}, error.status_code)


@app.exception_handler(RequestValidationError)
def handle_invalid_input(request, error):
    """
    Return validation errors without repeating the input.

    The input can contain characters that cannot be converted to JSON.
    """
    details = [
        {"loc": item["loc"], "msg": item["msg"], "type": item["type"]}
        for item in error.errors()
    ]
    return JSONResponse({"detail": details}, status_code=422)


@app.get("/", include_in_schema=False)
def read_page():
    """Return the web page."""
    return FileResponse(STATIC_DIR / "index.html")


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


@app.get(
    "/tasks/{task_id}/steps",
    response_model=list[Step],
    responses=NOT_FOUND,
    tags=["steps"],
)
def list_steps(task_id: TaskId, connection: Connection):
    """Return the steps of a task."""
    return [dict(row) for row in db.list_steps(connection, task_id)]


@app.post(
    "/tasks/{task_id}/steps",
    response_model=list[Step],
    status_code=status.HTTP_201_CREATED,
    responses=NOT_FOUND,
    tags=["steps"],
)
def add_steps(
    task_id: TaskId,
    steps: Annotated[list[StepInput], Body(min_length=1, max_length=20)],
    connection: Connection,
):
    """Save steps that a person has written or accepted."""
    values = [step.model_dump() for step in steps]
    return [dict(row) for row in db.add_steps(connection, task_id, values)]


@app.put(
    "/tasks/{task_id}/steps/{step_id}",
    response_model=list[Step],
    responses=NOT_FOUND,
    tags=["steps"],
)
def update_step(
    task_id: TaskId, step_id: TaskId, step: StepStatus, connection: Connection
):
    """Mark a step as done or not done."""
    rows = db.set_step_done(connection, task_id, step_id, step.done)
    return [dict(row) for row in rows]


@app.post(
    "/tasks/{task_id}/suggestions",
    response_model=Suggestions,
    responses=NOT_FOUND | AI_ERRORS,
    tags=["steps"],
)
def suggest_steps(task_id: TaskId, connection: Connection):
    """Ask an AI model for possible steps. Nothing is saved."""
    task = db.get_task(connection, task_id)
    topic = db.get_topic(connection, task["week"])
    return ai.suggest_steps(task["title"], task["type"], topic)


@app.get("/progress", response_model=list[WeekProgress], tags=["progress"])
def read_progress(connection: Connection):
    """Return the progress of every week."""
    return [dict(row) for row in db.progress_by_week(connection)]


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
