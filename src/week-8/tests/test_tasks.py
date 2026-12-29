# test_tasks.py
"""Tests for tasks, the review rule, and the progress."""

import pytest


def test_create_and_read_task(client):
    response = client.post(
        "/tasks", json={"title": "  Write tests  ", "week": 8}
    )
    assert response.status_code == 201
    task = response.json()
    assert task["title"] == "Write tests"
    assert task["done"] is False
    assert client.get(response.headers["Location"]).json() == task


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"title": "", "week": 8},
        {"title": "x" * 201, "week": 8},
        {"title": "Task", "week": 0},
        {"title": "Task", "week": 9},
        {"title": "Task", "week": 8, "type": "other"},
        {"title": "Task", "week": 8, "done": True},
    ],
)
def test_invalid_task_is_rejected(client, body):
    assert client.post("/tasks", json=body).status_code == 422
    assert client.get("/tasks").json() == []


def test_invalid_unicode_is_rejected(client):
    # This input caused a server error in the Week 7 version
    response = client.post(
        "/tasks",
        content=b'{"title": "\\ud800", "week": 8}',
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422


def test_duplicate_title_is_rejected(client, create_task):
    create_task("Same title")
    response = client.post("/tasks", json={"title": "Same title", "week": 1})
    assert response.status_code == 409


def test_filters_and_pages(client, create_task):
    first = create_task("First", week=1)
    create_task("Second", week=2)
    client.post(f"/tasks/{first['id']}/complete")

    def titles(query):
        return [task["title"] for task in client.get(f"/tasks{query}").json()]

    assert titles("") == ["First", "Second"]
    assert titles("?week=2") == ["Second"]
    assert titles("?done=true") == ["First"]
    assert titles("?limit=1&offset=1") == ["Second"]


def test_replace_and_delete_task(client, create_task):
    path = f"/tasks/{create_task()['id']}"
    response = client.put(path, json={"title": "New title", "week": 7})
    assert response.json()["title"] == "New title"
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/tasks/99"),
        ("DELETE", "/tasks/99"),
        ("POST", "/tasks/99/review"),
        ("POST", "/tasks/99/complete"),
        ("GET", "/tasks/99/steps"),
        ("POST", "/tasks/99/suggestions"),
    ],
)
def test_unknown_task(client, method, path):
    assert client.request(method, path).status_code == 404


def test_ai_assisted_task_needs_review(client, create_task):
    path = f"/tasks/{create_task(ai_model='claude-opus-5')['id']}"
    assert client.post(f"{path}/complete").status_code == 409
    assert client.get(path).json()["done"] is False

    client.post(f"{path}/review")
    assert client.post(f"{path}/complete").json()["done"] is True


def test_changing_the_model_removes_the_review(client, create_task):
    path = f"/tasks/{create_task(ai_model='claude-opus-5')['id']}"
    client.post(f"{path}/review")
    body = {"title": "Test task", "week": 8, "ai_model": "gpt-5.6-sol"}
    assert client.put(path, json=body).json()["reviewed"] is False


def test_sql_code_is_stored_as_text(client, create_task):
    title = "x'); DROP TABLE tasks; --"
    assert create_task(title)["title"] == title
    assert len(client.get("/tasks").json()) == 1


def test_progress(client, create_task):
    task = create_task(week=8)
    create_task("Second", week=8)
    client.post(f"/tasks/{task['id']}/complete")
    progress = client.get("/progress").json()
    assert len(progress) == 8
    assert progress[7]["completed"] == 1
    assert progress[7]["total"] == 2


def test_page_is_available(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Internship Task Assistant" in response.text
    assert client.get("/static/app.js").status_code == 200
