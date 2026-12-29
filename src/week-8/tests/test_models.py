# test_models.py
"""Unit tests for the Pydantic models."""

import pytest
from pydantic import ValidationError

from app.models import StepInput, StepStatus, Suggestions, TaskInput


def test_task_has_default_values():
    task = TaskInput(title="Write report", week=1)
    assert task.type == "code"
    assert task.file_name is None
    assert task.ai_model is None


def test_spaces_around_the_title_are_removed():
    assert TaskInput(title="  Write report  ", week=1).title == "Write report"


@pytest.mark.parametrize("week", [1, 8])
def test_first_and_last_week_are_valid(week):
    assert TaskInput(title="Task", week=week).week == week


@pytest.mark.parametrize("week", [0, 9, 1.5, None])
def test_other_weeks_are_rejected(week):
    with pytest.raises(ValidationError):
        TaskInput(title="Task", week=week)


def test_title_length_is_limited():
    assert len(TaskInput(title="a" * 200, week=1).title) == 200
    with pytest.raises(ValidationError):
        TaskInput(title="a" * 201, week=1)


@pytest.mark.parametrize("field", ["done", "reviewed"])
def test_protected_fields_are_rejected(field):
    with pytest.raises(ValidationError):
        TaskInput(title="Task", week=1, **{field: True})


def test_step_belongs_to_a_person_by_default():
    assert StepInput(text="Plan").source == "person"


def test_unknown_step_source_is_rejected():
    with pytest.raises(ValidationError):
        StepInput(text="Plan", source="robot")


def test_step_status_is_required():
    with pytest.raises(ValidationError):
        StepStatus()


@pytest.mark.parametrize("steps", [[], ["Step"] * 6, [" "]])
def test_invalid_suggestions_are_rejected(steps):
    with pytest.raises(ValidationError):
        Suggestions(steps=steps, model="test")
