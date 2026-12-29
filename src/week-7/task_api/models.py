# models.py
"""Pydantic models that define the input and output of the API."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]


class TaskInput(BaseModel):
    """Data that a client sends to create or replace a task."""

    # Reject unknown fields, so that spelling mistakes are not ignored
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "examples": [
                {
                    "title": "Build the task API",
                    "week": 7,
                    "type": "code",
                    "ai_model": "claude-opus-5",
                }
            ]
        },
    )

    title: ShortText
    week: int = Field(ge=1, le=8)
    type: Literal["code", "report"] = "code"
    file_name: ShortText | None = None
    ai_model: ShortText | None = None


class Task(BaseModel):
    """A task returned by the API."""

    id: int
    title: str
    week: int
    type: Literal["code", "report"]
    file_name: str | None
    ai_model: str | None
    reviewed: bool
    done: bool


class WeekProgress(BaseModel):
    """The number of completed and total tasks in one week."""

    week: int
    topic: str
    completed: int
    total: int


class ErrorMessage(BaseModel):
    """The format of error responses created by the application."""

    detail: str
