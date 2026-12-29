# Data Validation Report

## AI-Assisted Software Development Internship

**Week 7 – Web Development with FastAPI: Pydantic Models**

---

# Objective

The objective of this activity was to validate and serialize API data with Pydantic models. An API can receive any input, so it must check the data before using it.

---

# Why Pydantic?

In the previous weeks, input was checked with `if` statements and exceptions. Pydantic describes the expected data in a class and performs these checks automatically:

```python
from pydantic import BaseModel, Field, ValidationError

class TaskInput(BaseModel):
    title: str
    week: int = Field(ge=1, le=8)

task = TaskInput(title="Build API", week=7)
print(task.model_dump())  # Output: {'title': 'Build API', 'week': 7}

try:
    TaskInput(title="Build API", week=9)
except ValidationError as error:
    print(error.error_count())  # Output: 1
```

* `ge` means "greater than or equal to", and `le` means "less than or equal to".
* `model_dump()` converts a model into a dictionary.

---

# Models of the Project

Location: `src/week-7/task_api/models.py`

```python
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
```

| Element | Purpose |
| ------- | ------- |
| `StringConstraints` | Removes outer spaces and limits the length |
| `Field(ge=1, le=8)` | Allows only the weeks of the internship |
| `Literal["code", "report"]` | Allows only the listed values |
| `ShortText \| None = None` | Makes a field optional |
| `extra="forbid"` | Rejects unknown fields |
| `json_schema_extra` | Provides an example for the documentation |

---

# Separate Models for Input and Output

`TaskInput` and `Task` are different on purpose:

| Field | Input | Output | Reason |
| ----- | ----- | ------ | ------ |
| `title`, `week`, `type`, `file_name`, `ai_model` | Yes | Yes | Editable by the client |
| `id` | No | Yes | Assigned by the database |
| `reviewed`, `done` | No | Yes | Changed only by separate actions |

A client cannot create a task that is already completed, because `done` is not part of `TaskInput`. This protects the review rule at the edge of the application.

The output model also defines which data leaves the API. For example, SQLite stores `done` as `0` or `1`, while the `Task` model returns `false` or `true`.

---

# Validation Errors

FastAPI returns status code `422` when validation fails. The response for a task in week 9:

```json
{
  "detail": [
    {
      "type": "less_than_equal",
      "loc": ["body", "week"],
      "msg": "Input should be less than or equal to 8",
      "input": 9,
      "ctx": {"le": 8}
    }
  ]
}
```

`loc` shows where the problem is, and `msg` explains it. If several fields are invalid, all errors are returned together.

---

# Two Levels of Protection

| Check | Pydantic | Database |
| ----- | -------- | -------- |
| Correct data type and format | Yes | Partly |
| Week from 1 to 8 | Yes | Yes |
| Unique title | No | Yes |
| Review before completion | No | Yes |

Pydantic checks one request on its own and returns detailed messages. Rules that depend on stored data are checked by the database.

---

# Learning Outcomes

This activity covered the following skills:

* Defining data models with type hints.
* Limiting numbers, text, and allowed values.
* Using separate models for input and output.
* Reading validation error messages.
* Combining API validation with database constraints.

---

# Conclusion

Pydantic replaces many manual checks with one clear description of the data. The same description is used for validation, serialization, and documentation, so these parts stay consistent.

---

# References

* [Pydantic: Models](https://docs.pydantic.dev/latest/concepts/models/)
* [Pydantic: Fields](https://docs.pydantic.dev/latest/concepts/fields/)
* [FastAPI: Request Body](https://fastapi.tiangolo.com/tutorial/body/)
