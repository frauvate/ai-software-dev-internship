# test_steps.py
"""Tests for steps and AI suggestions. The AI service is replaced."""

import json

import pytest
import requests

from fakes import FakeResponse

VALID = FakeResponse(content=json.dumps({"steps": ["Plan", "Build"]}))


def test_suggestions_are_not_saved(client, create_task, fake_ai):
    calls = fake_ai(VALID)
    path = f"/tasks/{create_task('Prepare demo')['id']}"
    response = client.post(f"{path}/suggestions")
    assert response.json() == {
        "steps": ["Plan", "Build"],
        "model": "gemini-3.6-flash",
    }
    assert "Prepare demo" in calls[0]["messages"][1]["content"]
    assert client.get(f"{path}/steps").json() == []


@pytest.mark.parametrize(
    "problem", [FakeResponse(503), FakeResponse(429), requests.Timeout()]
)
def test_second_model_is_used(client, create_task, fake_ai, problem):
    fake_ai(problem, VALID)
    path = f"/tasks/{create_task()['id']}/suggestions"
    assert client.post(path).json()["model"] == "gemini-3.5-flash-lite"


@pytest.mark.parametrize(
    "results",
    [
        [FakeResponse(503), FakeResponse(503)],
        [FakeResponse(400)],
        [requests.ConnectionError()],
        [FakeResponse(content="no JSON")],
        [FakeResponse(content='{"steps": []}')],
        [FakeResponse(content='{"steps": "text"}')],
        [FakeResponse(content='{"other": 1}')],
    ],
)
def test_ai_problems_return_502(client, create_task, fake_ai, results):
    fake_ai(*results)
    path = f"/tasks/{create_task()['id']}/suggestions"
    assert client.post(path).status_code == 502


def test_missing_key_returns_503(client, create_task, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY")
    path = f"/tasks/{create_task()['id']}/suggestions"
    assert client.post(path).status_code == 503


def test_demo_mode_needs_no_key(client, create_task, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY")
    monkeypatch.setenv("AI_DEMO", "1")
    response = client.post(f"/tasks/{create_task()['id']}/suggestions")
    assert response.json()["model"] == "demo"


def test_accepted_steps_are_saved_and_updated(client, create_task):
    path = f"/tasks/{create_task()['id']}/steps"
    body = [{"text": "Plan", "source": "ai"}, {"text": "Build"}]
    response = client.post(path, json=body)
    assert response.status_code == 201
    assert [step["source"] for step in response.json()] == ["ai", "person"]

    step_path = f"{path}/{response.json()[0]['id']}"
    steps = client.put(step_path, json={"done": True}).json()
    assert [step["done"] for step in steps] == [True, False]


def test_step_belongs_to_one_task(client, create_task):
    first, second = create_task("First"), create_task("Second")
    steps = client.post(
        f"/tasks/{first['id']}/steps", json=[{"text": "Plan"}]
    ).json()
    path = f"/tasks/{second['id']}/steps/{steps[0]['id']}"
    assert client.put(path, json={"done": True}).status_code == 404


def test_deleting_a_task_removes_its_steps(client, create_task):
    path = f"/tasks/{create_task()['id']}"
    client.post(f"{path}/steps", json=[{"text": "Plan"}])
    assert client.delete(path).status_code == 204
    assert client.get(f"{path}/steps").status_code == 404
