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
