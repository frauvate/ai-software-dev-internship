# conftest.py
"""Shared test fixtures."""

import sys
from contextlib import closing
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parents[1]))

from app import ai, database  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(autouse=True)
def safe_environment(tmp_path, monkeypatch):
    """Use a temporary database and block the real AI service."""
    monkeypatch.setenv("TASKS_DATABASE", str(tmp_path / "test.db"))
    # Tests must never read the real key or send requests to the real API
    monkeypatch.setattr(ai, "load_dotenv", lambda path: None)
    monkeypatch.delenv("AI_DEMO", raising=False)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")

    def block_request(*args, **kwargs):
        pytest.fail("a test tried to use the network")

    monkeypatch.setattr(ai.requests, "post", block_request)


@pytest.fixture
def connection():
    """Return a connection to an empty database for unit tests."""
    database.create_tables()
    with closing(database.connect()) as test_connection:
        yield test_connection


@pytest.fixture
def client():
    """Return a test client for the complete API."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def create_task(client):
    """Return a function that creates a task and returns its data."""

    def create(title="Test task", week=8, **values):
        response = client.post(
            "/tasks", json={"title": title, "week": week, **values}
        )
        assert response.status_code == 201
        return response.json()

    return create


@pytest.fixture
def fake_ai(monkeypatch):
    """Return a function that defines the results of the AI service."""
    calls = []

    def configure(*results):
        remaining = list(results)

        def post(url, **kwargs):
            calls.append(kwargs["json"])
            result = remaining.pop(0)
            if isinstance(result, Exception):
                raise result
            return result

        monkeypatch.setattr(ai.requests, "post", post)
        return calls

    return configure
