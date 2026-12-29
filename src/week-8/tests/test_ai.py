# test_ai.py
"""Unit tests for the AI module. The AI service is replaced."""

import pytest
import requests

from app import ai
from fakes import FakeResponse

ANSWER = '{"steps": ["Plan", "Build"]}'


@pytest.mark.parametrize(
    "answer",
    [ANSWER, f"```json\n{ANSWER}\n```", f"Here are the steps: {ANSWER}"],
)
def test_json_is_found_in_the_answer(answer):
    suggestions = ai.parse_answer(answer, "test")
    assert suggestions.steps == ["Plan", "Build"]
    assert suggestions.model == "test"


@pytest.mark.parametrize(
    "answer", ["", "No JSON", "{}", '{"steps": []}', '{"steps": "Plan"}']
)
def test_unusable_answer_raises_error(answer):
    with pytest.raises(ai.AIError, match="invalid format"):
        ai.parse_answer(answer, "test")


def test_request_contains_model_and_prompts(fake_ai):
    calls = fake_ai(FakeResponse(content=ANSWER))
    assert ai.ask_model("key", "test-model", "My prompt") == ANSWER
    assert calls[0]["model"] == "test-model"
    assert [message["role"] for message in calls[0]["messages"]] == [
        "system",
        "user",
    ]
    assert calls[0]["messages"][1]["content"] == "My prompt"


@pytest.mark.parametrize("status_code", [429, 500, 502, 503, 504])
def test_temporary_error_returns_none(fake_ai, status_code):
    fake_ai(FakeResponse(status_code))
    assert ai.ask_model("key", "test-model", "Prompt") is None


def test_timeout_returns_none(fake_ai):
    fake_ai(requests.Timeout())
    assert ai.ask_model("key", "test-model", "Prompt") is None


@pytest.mark.parametrize("status_code", [400, 401, 404])
def test_permanent_error_is_not_hidden(fake_ai, status_code):
    fake_ai(FakeResponse(status_code))
    with pytest.raises(ai.AIError, match=str(status_code)):
        ai.ask_model("key", "test-model", "Prompt")


def test_unexpected_response_raises_error(fake_ai):
    response = FakeResponse()
    response.json = lambda: {"choices": []}
    fake_ai(response)
    with pytest.raises(ai.AIError, match="unexpected response"):
        ai.ask_model("key", "test-model", "Prompt")


def test_missing_key_has_its_own_status_code(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY")
    with pytest.raises(ai.AIError) as error:
        ai.suggest_steps("Task", "code", "FastAPI")
    assert error.value.status_code == 503
