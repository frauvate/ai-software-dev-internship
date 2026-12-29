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
