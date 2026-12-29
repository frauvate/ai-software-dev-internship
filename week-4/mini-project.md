# Task Manager Mini-Project Report

## AI-Assisted Software Development Internship

**Week 4 – Object-Oriented Programming in Python: Mini-Project**

---

# Objective

The objective of this mini-project was to apply object-oriented programming to a small business logic problem. The result is a task manager for internship work that demonstrates class inheritance, encapsulation, and object serialization.

---

# Requirements

The program should:

1. Store report tasks and coding tasks.
2. Reject empty titles and weeks outside the 8-week program.
3. Prevent two tasks from having the same title.
4. Calculate the overall progress.
5. Save tasks to a JSON file and load them again as objects of the correct class.
6. Prevent AI-assisted code from being completed without a human review.

The last rule is based on the **Human-in-the-Loop** guideline in the learning agreement, which requires AI-generated code to be reviewed before it is committed.

---

# Project Structure

```text
src/week-4/task_manager/
├── main.py      # Demonstration program
├── tasks.py     # Task classes and rules
├── board.py     # Collection of tasks
└── storage.py   # Saving and loading JSON
```

Each module has one responsibility. For example, the storage format can be changed without editing the task rules.

## Class Diagram

```text
Task (abstract)
├── ReportTask
└── CodingTask

TaskBoard ── contains ──> Task objects
```

The task classes use inheritance, because a coding task **is a** task. `TaskBoard` uses composition, because a board **has** tasks.

---

# Implementation

## Task Classes

Location: `src/week-4/task_manager/tasks.py`

```python
# tasks.py
"""Task classes for the internship task manager."""

from abc import ABC, abstractmethod


class TaskError(Exception):
    """Raised when a task rule is broken."""


class Task(ABC):
    """Abstract base class that contains the rules shared by all tasks."""

    def __init__(self, title, week, done=False):
        self.title = title
        self.week = week
        self._done = done

    @property
    def title(self):
        """Return the task title."""
        return self._title

    @title.setter
    def title(self, value):
        if not isinstance(value, str) or not value.strip():
            raise TaskError("title cannot be empty")
        self._title = value.strip()

    @property
    def week(self):
        """Return the internship week."""
        return self._week

    @week.setter
    def week(self, value):
        if type(value) is not int or not 1 <= value <= 8:
            raise TaskError("week must be an integer from 1 to 8")
        self._week = value

    @property
    def done(self):
        """Return True if the task is completed (read-only)."""
        return self._done

    def missing_requirement(self):
        """Return what blocks completion, or None if nothing does."""
        return None

    def complete(self):
        """Mark the task as done if its requirements are met."""
        missing = self.missing_requirement()
        if missing is not None:
            raise TaskError(f"cannot complete '{self.title}': {missing}")
        self._done = True

    @abstractmethod
    def describe(self):
        """Return a short description of the task type."""

    def to_dict(self):
        """Return the task as a dictionary that can be saved as JSON."""
        return {
            "type": type(self).__name__,
            "title": self.title,
            "week": self.week,
            "done": self.done,
        }

    def __str__(self):
        mark = "x" if self.done else " "
        return f"[{mark}] Week {self.week}: {self.title} ({self.describe()})"


class ReportTask(Task):
    """A written report stored in a markdown file."""

    def __init__(self, title, week, file_name, done=False):
        super().__init__(title, week, done)
        self.file_name = file_name

    def describe(self):
        """Return the report type and its file name."""
        return f"report, {self.file_name}"

    def to_dict(self):
        """Return the task data together with the file name."""
        return {**super().to_dict(), "file_name": self.file_name}


class CodingTask(Task):
    """A programming task that may use an AI model as an assistant."""

    def __init__(self, title, week, ai_model=None, reviewed=False, done=False):
        super().__init__(title, week, done)
        self.ai_model = ai_model
        self._reviewed = reviewed
        # A saved file must not bypass the review rule
        if done and self.missing_requirement() is not None:
            raise TaskError(f"'{title}' is done but was not reviewed")

    @property
    def reviewed(self):
        """Return True if a person has reviewed the code (read-only)."""
        return self._reviewed

    def review(self):
        """Record that a person has reviewed the code."""
        self._reviewed = True

    def missing_requirement(self):
        """Return a message if AI-assisted code was not reviewed."""
        if self.ai_model is not None and not self.reviewed:
            return "AI-assisted code needs a human review"
        return None

    def describe(self):
        """Return the task type and the AI model that assisted."""
        if self.ai_model is None:
            return "code"
        return f"code, assisted by {self.ai_model}"

    def to_dict(self):
        """Return the task data together with the AI details."""
        return {
            **super().to_dict(),
            "ai_model": self.ai_model,
            "reviewed": self.reviewed,
        }
```

* The setters of `title` and `week` validate values both when an object is created and when it is changed later.
* `done` and `reviewed` are read-only. They change only through `complete()` and `review()`.
* `complete()` is written once in `Task`. Subclasses only override `missing_requirement()` to add their own rules.

## Task Board

Location: `src/week-4/task_manager/board.py`

```python
# board.py
"""A collection class that manages task objects."""

from tasks import TaskError


class TaskBoard:
    """Stores tasks and answers questions about them."""

    def __init__(self, tasks=()):
        self._tasks = []
        for task in tasks:
            self.add(task)

    def add(self, task):
        """Add a task. Titles must be unique."""
        if any(existing.title == task.title for existing in self._tasks):
            raise TaskError(f"task already exists: {task.title}")
        self._tasks.append(task)

    def find(self, title):
        """Return the task with the given title."""
        for task in self._tasks:
            if task.title == title:
                return task
        raise TaskError(f"task not found: {title}")

    def pending(self):
        """Return a list of the tasks that are not done."""
        return [task for task in self._tasks if not task.done]

    def progress(self):
        """Return the percentage of completed tasks."""
        if not self._tasks:
            return 0.0
        completed = len(self._tasks) - len(self.pending())
        return completed / len(self._tasks) * 100

    def __len__(self):
        return len(self._tasks)

    def __iter__(self):
        return iter(self._tasks)
```

The special methods `__len__` and `__iter__` allow a board to be used with `len()` and in `for` loops.

## Object Serialization

Serialization converts an object into a format that can be stored. JSON does not support custom classes, so each object is first converted into a dictionary:

```text
Object -> to_dict() -> JSON file -> task_from_dict() -> Object
```

Location: `src/week-4/task_manager/storage.py`

```python
# storage.py
"""Save a task board to a JSON file and load it again."""

import json

from board import TaskBoard
from tasks import CodingTask, ReportTask, TaskError

# Only these classes can be created from a file
TASK_TYPES = {
    "CodingTask": CodingTask,
    "ReportTask": ReportTask,
}


def task_from_dict(data):
    """Create the correct task object from a dictionary."""
    try:
        fields = dict(data)
        task_class = TASK_TYPES[fields.pop("type")]
        return task_class(**fields)
    except (KeyError, TypeError, ValueError) as error:
        raise TaskError(f"invalid task data: {data}") from error


def save_board(board, path):
    """Write all tasks to a JSON file."""
    path.parent.mkdir(exist_ok=True)
    data = [task.to_dict() for task in board]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def load_board(path):
    """Read a JSON file and return a new task board."""
    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)
    return TaskBoard(task_from_dict(item) for item in data)
```

The `type` field records which class to create when the file is loaded. Only classes listed in `TASK_TYPES` are accepted, so a file cannot create arbitrary objects.

Python also provides the `pickle` module for serialization. JSON was preferred because it is readable in any editor and because loading an untrusted `pickle` file can execute harmful code.

## Demonstration Program

Location: `src/week-4/task_manager/main.py`

```python
# main.py
"""Demonstrate the internship task manager."""

from pathlib import Path

from board import TaskBoard
from storage import load_board, save_board
from tasks import CodingTask, ReportTask, TaskError

BOARD_FILE = Path(__file__).parent.parent / "output" / "tasks.json"


def print_board(board):
    """Print every task and the overall progress."""
    for task in board:
        print(task)
    print(f"Progress: {board.progress():.0f}%")


def main():
    """Create, update, save, and reload a task board."""
    board = TaskBoard([
        ReportTask("Explain OOP principles", 4, "oop-principles.md"),
        CodingTask("Write practice classes", 4),
        CodingTask("Build task manager", 4, ai_model="claude-opus-5"),
    ])

    print("--- New board ---")
    print_board(board)

    print("\n--- Completing tasks ---")
    board.find("Write practice classes").complete()
    ai_task = board.find("Build task manager")
    try:
        ai_task.complete()
    except TaskError as error:
        print(f"TaskError: {error}")
    ai_task.review()
    ai_task.complete()
    print("Completed after review")

    print("\n--- Invalid input ---")
    try:
        CodingTask("Deploy the project", 12)
    except TaskError as error:
        print(f"TaskError: {error}")

    save_board(board, BOARD_FILE)
    print(f"\n--- Loaded from {BOARD_FILE.name} ---")
    loaded = load_board(BOARD_FILE)
    print_board(loaded)
    print(f"Object types: {[type(task).__name__ for task in loaded]}")


if __name__ == "__main__":
    main()
```

---

# Running the Project

Execution from the repository root:

```bash
python src/week-4/task_manager/main.py
```

Output:

```text
--- New board ---
[ ] Week 4: Explain OOP principles (report, oop-principles.md)
[ ] Week 4: Write practice classes (code)
[ ] Week 4: Build task manager (code, assisted by claude-opus-5)
Progress: 0%

--- Completing tasks ---
TaskError: cannot complete 'Build task manager': AI-assisted code needs a human review
Completed after review

--- Invalid input ---
TaskError: week must be an integer from 1 to 8

--- Loaded from tasks.json ---
[ ] Week 4: Explain OOP principles (report, oop-principles.md)
[x] Week 4: Write practice classes (code)
[x] Week 4: Build task manager (code, assisted by claude-opus-5)
Progress: 67%
Object types: ['ReportTask', 'CodingTask', 'CodingTask']
```

The last task in the generated `src/week-4/output/tasks.json` file:

```json
{
  "type": "CodingTask",
  "title": "Build task manager",
  "week": 4,
  "done": true,
  "ai_model": "claude-opus-5",
  "reviewed": true
}
```

---

# Manual Checks

The following cases were checked manually. Automated unit tests are part of Week 8.

| Case | Expected Result | Result |
| ---- | --------------- | ------ |
| Complete AI-assisted code without a review | `TaskError` | Passed |
| Create a task for week 12 | `TaskError` | Passed |
| Create a task with an empty title | `TaskError` | Passed |
| Add two tasks with the same title | `TaskError` | Passed |
| Load a task with an unknown type | `TaskError` | Passed |
| Load a task with a missing field | `TaskError` | Passed |
| Load AI-assisted code marked as done but not reviewed | `TaskError` | Passed |
| Calculate the progress of an empty board | `0.0` | Passed |
| Save and load a board | Same data and classes | Passed |

The review rule was initially checked only in `complete()`. This meant that an edited JSON file could load an unreviewed task as completed. A check was added to the `CodingTask` constructor to close this gap.

---

# Limitations

* Saving replaces the whole file, even if only one task has changed.
* The program does not support several users working at the same time.
* Tasks are managed from code, because there is no user interface.

A relational database, introduced in Week 6, addresses the first two points. A web API, introduced in Week 7, can provide access from other programs.

---

# Learning Outcomes

This activity covered the following skills:

* Turning requirements into classes and rules.
* Sharing logic through an abstract base class.
* Protecting object state with properties.
* Combining inheritance and composition.
* Dividing a program into modules with clear responsibilities.
* Serializing objects to JSON and restoring them safely.

---

# Conclusion

The mini-project showed how object-oriented design keeps rules close to the data they protect. New task types can be added by creating a subclass and registering it in `TASK_TYPES`, without changing the board. The project also provides a practical basis for the database and web API topics in the following weeks.

---

# References

* [Python Documentation: json](https://docs.python.org/3/library/json.html)
* [Python Documentation: pickle](https://docs.python.org/3/library/pickle.html)
* [Internship Learning Agreement](../docs/learning-agreement.md)
