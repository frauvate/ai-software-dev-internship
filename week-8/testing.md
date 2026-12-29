# Testing Report

## AI-Assisted Software Development Internship

**Week 8 – Capstone Project & Wrap-up: Automated Testing**

---

# Objective

The objective of this activity was to verify the capstone project with automated tests. In the previous weeks, the programs were checked manually. Automated tests can be repeated after every change.

---

# Introduction to pytest

`pytest` finds functions whose names start with `test_` and checks their `assert` statements:

```python
def test_addition():
    assert 2 + 3 == 5
```

| Feature | Purpose |
| ------- | ------- |
| Fixture | Prepares something that several tests need |
| `parametrize` | Runs the same test with different values |
| `monkeypatch` | Replaces a function or variable during one test |
| `TestClient` | Sends requests to FastAPI without starting a server |

---

# Test Environment

Location: `src/week-8/tests/conftest.py`

```python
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
```

* Every test uses a new temporary database, so tests cannot influence each other or real data.
* Requests to the real AI service are blocked. The tests are therefore fast, free, and do not depend on the internet.

---

# Unit Tests and API Tests

The test suite works on two levels:

| Level | Tested part | Files |
| ----- | ----------- | ----- |
| Unit test | One function or model without the web API | `test_models.py`, `test_database.py`, `test_ai.py` |
| API test | The complete path from the request to the database | `test_tasks.py`, `test_steps.py` |

The review rule shows the difference. The unit test calls the database functions directly:

```python
def test_review_is_required_for_ai_assisted_work(connection):
    task = add_task(connection, ai_model="gemini-3.6-flash")
    with pytest.raises(db.ConflictError, match="human review"):
        db.complete_task(connection, task["id"])
    db.review_task(connection, task["id"])
    assert db.complete_task(connection, task["id"])["done"] == 1
```

The API test checks the same rule from the view of a client:

```python
def test_ai_assisted_task_needs_review(client, create_task):
    path = f"/tasks/{create_task(ai_model='claude-opus-5')['id']}"
    assert client.post(f"{path}/complete").status_code == 409
    assert client.get(path).json()["done"] is False

    client.post(f"{path}/review")
    assert client.post(f"{path}/complete").json()["done"] is True
```

A failing unit test shows the exact function that causes a problem. An API test shows whether the parts work together.

---

# Replacing the AI Service

The answers of a real model change and cannot be predicted. The tests use a small replacement class instead and define what the service returns:

Location: `src/week-8/tests/fakes.py`

```python
# fakes.py
"""Replacements for objects that would need a network connection."""


class FakeResponse:
    """A small replacement for a response of the requests library."""

    def __init__(self, status_code=200, content=""):
        self.status_code = status_code
        self.ok = status_code < 400
        self._content = content

    def json(self):
        """Return the content in the format of the Gemini API."""
        return {"choices": [{"message": {"content": self._content}}]}
```

The following fixture in `conftest.py` returns these objects instead of sending a request:

```python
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
```

This also makes it possible to test problems that are difficult to cause on purpose, such as a timeout.

---

# Test Results

```powershell
python -m pytest src/week-8
```

**Result: 93 tests passed.**

| Area | Level | Tests | Examples |
| ---- | ----- | ----- | -------- |
| Tasks and review rule | API | 23 | Create, filter, replace, delete, invalid input |
| Steps and suggestions | API | 16 | Second model, invalid answers, missing key, demo mode |
| Models | Unit | 17 | Default values, limits, protected fields |
| Database | Unit | 17 | Constraints, transactions, progress |
| AI module | Unit | 20 | Request content, JSON parsing, temporary and permanent errors |

`parametrize` runs one test function several times, so there are more tests than functions.

## Checking the Tests

A test is useful only if it fails when the code is wrong. Four rules were therefore removed, each in its own temporary copy of the project:

| Change | Result |
| ------ | ------ |
| The review constraint was removed from the database | 2 tests failed, as expected |
| Changing the AI model no longer removed the review | 2 tests failed, as expected |
| The number of suggestions was no longer limited | 4 tests failed, as expected |
| The rate limit error 429 was no longer temporary | 2 tests failed, as expected |

This check also improved the tests. The first version of one unit test read the list of temporary errors from the application, so it did not detect the last change. The expected values are now written in the test itself.

---

# Manual Browser Test

The web page was also tested in Microsoft Edge with the real Gemini API:

| Case | Result |
| ---- | ------ |
| Add, complete, and delete a task | Passed |
| Complete an unreviewed AI-assisted task | Error message is displayed |
| Request suggestions and save two of them | Passed |
| Reload the list after marking a step as done | Status is kept |
| Title that contains HTML code | Displayed as text |
| Display on a screen with a width of 375 pixels | No horizontal scrolling |

---

# Learning Outcomes

This activity covered the following skills:

* Writing tests with `pytest`.
* Combining unit tests with API tests.
* Isolating tests with fixtures and temporary databases.
* Testing several inputs with `parametrize`.
* Replacing an external service with predictable answers.
* Checking whether tests detect a real error.

---

# Conclusion

The automated tests cover the main rules of the application and finish within a few seconds. They do not judge the quality of AI suggestions or the appearance of the page, so manual checks remain necessary.

---

# References

* [pytest Documentation](https://docs.pytest.org/)
* [FastAPI: Testing](https://fastapi.tiangolo.com/tutorial/testing/)
