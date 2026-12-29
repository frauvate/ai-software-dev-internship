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
