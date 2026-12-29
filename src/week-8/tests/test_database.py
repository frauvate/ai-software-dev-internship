# test_database.py
"""Unit tests for the database functions and the rules in schema.sql."""

import sqlite3

import pytest

from app import database as db


def add_task(connection, title="Test task", **values):
    """Insert a task directly through the database module."""
    defaults = {"week": 8, "type": "code", "file_name": None, "ai_model": None}
    return db.create_task(connection, {**defaults, "title": title, **values})


def test_created_task_is_open_and_not_reviewed(connection):
    task = add_task(connection)
    assert dict(db.get_task(connection, task["id"])) == {
        "id": task["id"],
        "title": "Test task",
        "week": 8,
        "type": "code",
        "file_name": None,
        "ai_model": None,
        "reviewed": 0,
        "done": 0,
    }


@pytest.mark.parametrize(
    "function",
    [db.get_task, db.review_task, db.complete_task, db.delete_task],
)
def test_unknown_task_raises_error(connection, function):
    with pytest.raises(db.NotFoundError):
        function(connection, 99)


def test_duplicate_title_raises_conflict(connection):
    add_task(connection)
    with pytest.raises(db.ConflictError, match="already exists"):
        add_task(connection)


def test_list_tasks_combines_filters(connection):
    first = add_task(connection, "First", week=1)
    add_task(connection, "Second", week=1)
    add_task(connection, "Third", week=2)
    db.complete_task(connection, first["id"])
    tasks = db.list_tasks(connection, week=1, done=False, limit=10, offset=0)
    assert [task["title"] for task in tasks] == ["Second"]


def test_review_is_required_for_ai_assisted_work(connection):
    task = add_task(connection, ai_model="gemini-3.6-flash")
    with pytest.raises(db.ConflictError, match="human review"):
        db.complete_task(connection, task["id"])
    db.review_task(connection, task["id"])
    assert db.complete_task(connection, task["id"])["done"] == 1


def test_review_is_kept_if_the_model_does_not_change(connection):
    values = {
        "title": "Test task",
        "week": 8,
        "type": "code",
        "file_name": None,
        "ai_model": "gemini-3.6-flash",
    }
    task = db.create_task(connection, values)
    db.review_task(connection, task["id"])
    values["title"] = "New title"
    assert db.replace_task(connection, task["id"], values)["reviewed"] == 1
    values["ai_model"] = "gemini-3.5-flash-lite"
    assert db.replace_task(connection, task["id"], values)["reviewed"] == 0


@pytest.mark.parametrize(
    "values", [{"week": 9}, {"type": "video"}, {"title": " "}]
)
def test_database_rejects_invalid_values(connection, values):
    with pytest.raises(sqlite3.IntegrityError):
        add_task(connection, **values)


def test_id_of_a_deleted_task_is_not_reused(connection):
    first = add_task(connection)
    db.delete_task(connection, first["id"])
    assert add_task(connection)["id"] > first["id"]


def test_steps_are_saved_together_or_not_at_all(connection):
    task = add_task(connection)
    steps = [
        {"text": "Valid step", "source": "person"},
        {"text": "Invalid step", "source": "robot"},
    ]
    with pytest.raises(sqlite3.IntegrityError):
        db.add_steps(connection, task["id"], steps)
    assert db.list_steps(connection, task["id"]) == []


def test_unknown_step_raises_error(connection):
    task = add_task(connection)
    with pytest.raises(db.NotFoundError, match="step"):
        db.set_step_done(connection, task["id"], 99, True)


def test_progress_contains_weeks_without_tasks(connection):
    task = add_task(connection)
    add_task(connection, "Second")
    db.complete_task(connection, task["id"])
    progress = db.progress_by_week(connection)
    assert [row["total"] for row in progress] == [0] * 7 + [2]
    assert progress[7]["completed"] == 1


def test_creating_tables_twice_keeps_the_data(connection):
    add_task(connection)
    db.create_tables()
    assert len(db.list_tasks(connection, None, None, 10, 0)) == 1
    assert db.get_topic(connection, 8) == "Capstone Project"
