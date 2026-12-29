# database.py
"""Database access for tasks and steps."""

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


class NotFoundError(Exception):
    """Raised when a task or step does not exist."""


class ConflictError(Exception):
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
                raise ConflictError(message) from error
        raise


def _write_to_task(connection, sql, parameters):
    """Run a statement for one task and check that the task exists."""
    if _write(connection, sql, parameters).rowcount == 0:
        raise NotFoundError("task not found")


def get_task(connection, task_id):
    """Return one task."""
    task = connection.execute(
        f"SELECT {TASK_COLUMNS} FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    if task is None:
        raise NotFoundError("task not found")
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


def list_steps(connection, task_id):
    """Return the steps of a task."""
    get_task(connection, task_id)
    return connection.execute(
        "SELECT id, text, source, done FROM steps "
        "WHERE task_id = ? ORDER BY id",
        (task_id,),
    ).fetchall()


def add_steps(connection, task_id, steps):
    """Save the steps of a task in one transaction and return all steps."""
    get_task(connection, task_id)
    with connection:
        connection.executemany(
            "INSERT INTO steps (task_id, text, source) "
            "VALUES (:task_id, :text, :source)",
            [{**step, "task_id": task_id} for step in steps],
        )
    return list_steps(connection, task_id)


def set_step_done(connection, task_id, step_id, done):
    """Change the status of a step and return all steps of the task."""
    cursor = _write(
        connection,
        "UPDATE steps SET done = ? WHERE id = ? AND task_id = ?",
        (done, step_id, task_id),
    )
    if cursor.rowcount == 0:
        raise NotFoundError("step not found")
    return list_steps(connection, task_id)


def get_topic(connection, week):
    """Return the topic of a week."""
    return connection.execute(
        "SELECT topic FROM weeks WHERE id = ?", (week,)
    ).fetchone()["topic"]


def progress_by_week(connection):
    """Return the number of completed and total tasks for every week."""
    return connection.execute(
        "SELECT weeks.id AS week, weeks.topic, COUNT(tasks.id) AS total, "
        "COALESCE(SUM(tasks.done), 0) AS completed "
        "FROM weeks LEFT JOIN tasks ON tasks.week_id = weeks.id "
        "GROUP BY weeks.id ORDER BY weeks.id"
    ).fetchall()
