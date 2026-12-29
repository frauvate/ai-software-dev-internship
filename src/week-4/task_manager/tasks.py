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
