# database.py
"""CRUD operations for the task manager database."""

import sqlite3
from pathlib import Path

SCHEMA_FILE = Path(__file__).parent / "schema.sql"

# Readable messages for the rules defined in schema.sql
CONSTRAINT_MESSAGES = {
    "FOREIGN KEY": "week must be from 1 to 8",
    "UNIQUE constraint": "a task with this title already exists",
    "NOT NULL constraint": "title is required",
    "title_not_empty": "title cannot be empty",
    "valid_type": "type must be 'code' or 'report'",
    "review_required": "AI-assisted work needs a human review first",
}


class TaskError(Exception):
    """Raised when a task operation is not possible."""


def connect(path):
    """Open the database and create the tables if they do not exist."""
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row  # Access columns by name
    # SQLite checks foreign keys only if this is enabled per connection
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
    return connection


def _write(connection, sql, parameters):
    """Run one statement in a transaction and return the cursor."""
    try:
        with connection:  # Commits on success, rolls back on an error
            return connection.execute(sql, parameters)
    except sqlite3.IntegrityError as error:
        raise TaskError(explain(error)) from error


def _write_to_task(connection, sql, parameters):
    """Run a statement for one task and check that the task exists."""
    if _write(connection, sql, parameters).rowcount == 0:
        raise TaskError("task not found")


def explain(error):
    """Convert a constraint error into a readable message."""
    for name, message in CONSTRAINT_MESSAGES.items():
        if name in str(error):
            return message
    return str(error)


def create_task(
    connection, title, week, task_type="code", file_name=None, ai_model=None
):
    """Insert a task and return its ID."""
    cursor = _write(
        connection,
        "INSERT INTO tasks (title, week_id, type, file_name, ai_model) "
        "VALUES (?, ?, ?, ?, ?)",
        (title.strip(), week, task_type, file_name, ai_model),
    )
    return cursor.lastrowid


def get_task(connection, task_id):
    """Return one task."""
    task = connection.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    if task is None:
        raise TaskError("task not found")
    return task


def list_tasks(connection, week=None, done=None):
    """Return the tasks with their week topic, optionally filtered."""
    return connection.execute(
        "SELECT tasks.*, weeks.topic FROM tasks "
        "JOIN weeks ON weeks.id = tasks.week_id "
        "WHERE (:week IS NULL OR tasks.week_id = :week) "
        "AND (:done IS NULL OR tasks.done = :done) "
        "ORDER BY tasks.week_id, tasks.id",
        {"week": week, "done": done},
    ).fetchall()


def rename_task(connection, task_id, title):
    """Change the title of a task."""
    _write_to_task(
        connection,
        "UPDATE tasks SET title = ? WHERE id = ?",
        (title.strip(), task_id),
    )


def review_task(connection, task_id):
    """Record that a person has reviewed the task."""
    _write_to_task(
        connection, "UPDATE tasks SET reviewed = 1 WHERE id = ?", (task_id,)
    )


def complete_task(connection, task_id):
    """Mark a task as done."""
    _write_to_task(
        connection, "UPDATE tasks SET done = 1 WHERE id = ?", (task_id,)
    )


def delete_task(connection, task_id):
    """Delete a task."""
    _write_to_task(connection, "DELETE FROM tasks WHERE id = ?", (task_id,))


def progress_by_week(connection):
    """Return the number of completed and total tasks for every week."""
    return connection.execute(
        "SELECT weeks.id, weeks.topic, COUNT(tasks.id) AS total, "
        "COALESCE(SUM(tasks.done), 0) AS completed "
        "FROM weeks LEFT JOIN tasks ON tasks.week_id = weeks.id "
        "GROUP BY weeks.id ORDER BY weeks.id"
    ).fetchall()


def import_tasks(connection, items):
    """
    Insert tasks in the JSON format of the Week 4 project.

    All tasks are inserted in one transaction. If one task is invalid,
    none of them is saved.
    """
    types = {"CodingTask": "code", "ReportTask": "report"}
    try:
        rows = [
            {
                "title": item["title"],
                "week": item["week"],
                "type": types[item["type"]],
                "file_name": item.get("file_name"),
                "ai_model": item.get("ai_model"),
                "reviewed": int(item.get("reviewed", False)),
                "done": int(item["done"]),
            }
            for item in items
        ]
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise TaskError("invalid task data") from error

    try:
        with connection:
            connection.executemany(
                "INSERT INTO tasks (title, week_id, type, file_name, "
                "ai_model, reviewed, done) VALUES (:title, :week, :type, "
                ":file_name, :ai_model, :reviewed, :done)",
                rows,
            )
    except sqlite3.IntegrityError as error:
        raise TaskError(explain(error)) from error
    except sqlite3.ProgrammingError as error:  # Unsupported value type
        raise TaskError("invalid task data") from error
    return len(rows)
