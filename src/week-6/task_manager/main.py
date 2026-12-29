# main.py
"""Manage internship tasks in a local SQLite database."""

import argparse
import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import database as db

DEFAULT_DATABASE = Path(__file__).parent.parent / "output" / "tasks.db"


def print_task(task):
    """Print one task as a single line."""
    mark = "x" if task["done"] else " "
    details = task["type"]
    if task["ai_model"]:
        review = "reviewed" if task["reviewed"] else "not reviewed"
        details += f", {task['ai_model']}, {review}"
    print(f"{task['id']:>3} [{mark}] Week {task['week_id']}: "
          f"{task['title']} ({details})")


def run_command(connection, args):
    """Run the selected command."""
    if args.command == "add":
        task_id = db.create_task(
            connection, args.title, args.week,
            args.type, args.file_name, args.ai_model,
        )
        print_task(db.get_task(connection, task_id))
    elif args.command == "list":
        done = 0 if args.pending else None
        for task in db.list_tasks(connection, args.week, done):
            print_task(task)
    elif args.command == "rename":
        db.rename_task(connection, args.id, args.title)
        print_task(db.get_task(connection, args.id))
    elif args.command == "review":
        db.review_task(connection, args.id)
        print_task(db.get_task(connection, args.id))
    elif args.command == "complete":
        db.complete_task(connection, args.id)
        print_task(db.get_task(connection, args.id))
    elif args.command == "delete":
        db.delete_task(connection, args.id)
        print(f"Deleted task {args.id}")
    elif args.command == "progress":
        for week in db.progress_by_week(connection):
            print(f"Week {week['id']}: {week['completed']}/{week['total']} "
                  f"{week['topic']}")
    elif args.command == "import":
        items = json.loads(args.file.read_text(encoding="utf-8"))
        print(f"Imported tasks: {db.import_tasks(connection, items)}")


def create_parser():
    """Define the commands and their arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE)
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="create a task")
    add.add_argument("title")
    add.add_argument("week", type=int)
    add.add_argument("--type", default="code", help="code or report")
    add.add_argument("--file-name")
    add.add_argument("--ai-model")

    show = commands.add_parser("list", help="show tasks")
    show.add_argument("--week", type=int)
    show.add_argument("--pending", action="store_true")

    rename = commands.add_parser("rename", help="change a title")
    rename.add_argument("id", type=int)
    rename.add_argument("title")

    for name, text in [
        ("review", "record a human review"),
        ("complete", "mark a task as done"),
        ("delete", "remove a task"),
    ]:
        commands.add_parser(name, help=text).add_argument("id", type=int)

    commands.add_parser("progress", help="show the progress of every week")
    load = commands.add_parser("import", help="load tasks from Week 4 JSON")
    load.add_argument("file", type=Path)
    return parser


def main():
    """Open the database, run one command, and report errors."""
    args = create_parser().parse_args()
    try:
        args.database.parent.mkdir(parents=True, exist_ok=True)
        with closing(db.connect(args.database)) as connection:
            run_command(connection, args)
    except (db.TaskError, sqlite3.Error, OSError, ValueError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
