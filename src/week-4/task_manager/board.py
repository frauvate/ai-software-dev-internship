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
