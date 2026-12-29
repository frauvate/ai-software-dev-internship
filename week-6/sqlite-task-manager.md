# SQLite Task Manager Report

## AI-Assisted Software Development Internship

**Week 6 – Relational Databases and SQL Integration: Python and SQLite**

---

# Objective

The objective of this project was to connect Python to a SQLite database and implement CRUD operations. The task manager from Week 4 was moved from a JSON file to a relational database.

---

# Project Structure

```text
src/week-6/task_manager/
├── schema.sql    # Tables and constraints
├── database.py   # CRUD operations
└── main.py       # Command-line program
```

All SQL statements are in `schema.sql` and `database.py`. The command-line program only calls functions, so another interface can use the same database code later.

---

# Database Schema

Location: `src/week-6/task_manager/schema.sql`

```sql
-- schema.sql
-- Tables for the internship task manager

CREATE TABLE IF NOT EXISTS weeks (
    id    INTEGER PRIMARY KEY CHECK (id BETWEEN 1 AND 8),
    topic TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tasks (
    id        INTEGER PRIMARY KEY,
    week_id   INTEGER NOT NULL,
    title     TEXT NOT NULL UNIQUE,
    type      TEXT NOT NULL,
    file_name TEXT,
    ai_model  TEXT,
    reviewed  INTEGER NOT NULL DEFAULT 0 CHECK (reviewed IN (0, 1)),
    done      INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1)),

    FOREIGN KEY (week_id) REFERENCES weeks (id),
    CONSTRAINT title_not_empty CHECK (length(trim(title)) > 0),
    CONSTRAINT valid_type CHECK (type IN ('code', 'report')),
    -- AI-assisted work can only be completed after a human review
    CONSTRAINT review_required
        CHECK (done = 0 OR ai_model IS NULL OR reviewed = 1)
);

INSERT INTO weeks (id, topic) VALUES
    (1, 'Development Environment'),
    (2, 'Python Fundamentals'),
    (3, 'Data Structures'),
    (4, 'Object-Oriented Programming'),
    (5, 'Prompt Engineering'),
    (6, 'Databases and SQL'),
    (7, 'FastAPI'),
    (8, 'Capstone Project')
ON CONFLICT (id) DO NOTHING;
```

SQLite has no separate boolean type, so `reviewed` and `done` store `0` or `1`. `IF NOT EXISTS` and `ON CONFLICT` allow the script to run every time the program starts without changing existing data.

---

# CRUD Operations

Location: `src/week-6/task_manager/database.py`

```python
# database.py
"""CRUD operations for the task manager database."""

import sqlite3
from pathlib import Path

SCHEMA_FILE = Path(__file__).parent / "schema.sql"

# Readable messages for the rules defined in schema.sql
CONSTRAINT_MESSAGES = {
    "FOREIGN KEY": "week must be from 1 to 8",
    "UNIQUE constraint": "a task with this title already exists",
    "NOT NULL constraint": "title is required",
    "title_not_empty": "title cannot be empty",
    "valid_type": "type must be 'code' or 'report'",
    "review_required": "AI-assisted work needs a human review first",
}


class TaskError(Exception):
    """Raised when a task operation is not possible."""


def connect(path):
    """Open the database and create the tables if they do not exist."""
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row  # Access columns by name
    # SQLite checks foreign keys only if this is enabled per connection
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
    return connection


def _write(connection, sql, parameters):
    """Run one statement in a transaction and return the cursor."""
    try:
        with connection:  # Commits on success, rolls back on an error
            return connection.execute(sql, parameters)
    except sqlite3.IntegrityError as error:
        raise TaskError(explain(error)) from error


def _write_to_task(connection, sql, parameters):
    """Run a statement for one task and check that the task exists."""
    if _write(connection, sql, parameters).rowcount == 0:
        raise TaskError("task not found")


def explain(error):
    """Convert a constraint error into a readable message."""
    for name, message in CONSTRAINT_MESSAGES.items():
        if name in str(error):
            return message
    return str(error)


def create_task(
    connection, title, week, task_type="code", file_name=None, ai_model=None
):
    """Insert a task and return its ID."""
    cursor = _write(
        connection,
        "INSERT INTO tasks (title, week_id, type, file_name, ai_model) "
        "VALUES (?, ?, ?, ?, ?)",
        (title.strip(), week, task_type, file_name, ai_model),
    )
    return cursor.lastrowid


def get_task(connection, task_id):
    """Return one task."""
    task = connection.execute(
        "SELECT * FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()
    if task is None:
        raise TaskError("task not found")
    return task


def list_tasks(connection, week=None, done=None):
    """Return the tasks with their week topic, optionally filtered."""
    return connection.execute(
        "SELECT tasks.*, weeks.topic FROM tasks "
        "JOIN weeks ON weeks.id = tasks.week_id "
        "WHERE (:week IS NULL OR tasks.week_id = :week) "
        "AND (:done IS NULL OR tasks.done = :done) "
        "ORDER BY tasks.week_id, tasks.id",
        {"week": week, "done": done},
    ).fetchall()


def rename_task(connection, task_id, title):
    """Change the title of a task."""
    _write_to_task(
        connection,
        "UPDATE tasks SET title = ? WHERE id = ?",
        (title.strip(), task_id),
    )


def review_task(connection, task_id):
    """Record that a person has reviewed the task."""
    _write_to_task(
        connection, "UPDATE tasks SET reviewed = 1 WHERE id = ?", (task_id,)
    )


def complete_task(connection, task_id):
    """Mark a task as done."""
    _write_to_task(
        connection, "UPDATE tasks SET done = 1 WHERE id = ?", (task_id,)
    )


def delete_task(connection, task_id):
    """Delete a task."""
    _write_to_task(connection, "DELETE FROM tasks WHERE id = ?", (task_id,))


def progress_by_week(connection):
    """Return the number of completed and total tasks for every week."""
    return connection.execute(
        "SELECT weeks.id, weeks.topic, COUNT(tasks.id) AS total, "
        "COALESCE(SUM(tasks.done), 0) AS completed "
        "FROM weeks LEFT JOIN tasks ON tasks.week_id = weeks.id "
        "GROUP BY weeks.id ORDER BY weeks.id"
    ).fetchall()


def import_tasks(connection, items):
    """
    Insert tasks in the JSON format of the Week 4 project.

    All tasks are inserted in one transaction. If one task is invalid,
    none of them is saved.
    """
    types = {"CodingTask": "code", "ReportTask": "report"}
    try:
        rows = [
            {
                "title": item["title"],
                "week": item["week"],
                "type": types[item["type"]],
                "file_name": item.get("file_name"),
                "ai_model": item.get("ai_model"),
                "reviewed": int(item.get("reviewed", False)),
                "done": int(item["done"]),
            }
            for item in items
        ]
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise TaskError("invalid task data") from error

    try:
        with connection:
            connection.executemany(
                "INSERT INTO tasks (title, week_id, type, file_name, "
                "ai_model, reviewed, done) VALUES (:title, :week, :type, "
                ":file_name, :ai_model, :reviewed, :done)",
                rows,
            )
    except sqlite3.IntegrityError as error:
        raise TaskError(explain(error)) from error
    except sqlite3.ProgrammingError as error:  # Unsupported value type
        raise TaskError("invalid task data") from error
    return len(rows)
```

| Operation | Functions |
| --------- | --------- |
| Create | `create_task()`, `import_tasks()` |
| Read | `get_task()`, `list_tasks()`, `progress_by_week()` |
| Update | `rename_task()`, `review_task()`, `complete_task()` |
| Delete | `delete_task()` |

## Design Decisions

* **Parameterized queries:** Every value is passed with a `?` or a named placeholder such as `:week`.
* **Transactions:** `with connection:` commits after success and rolls back after an error. It does not close the connection, so `main.py` uses `closing()`.
* **Missing rows:** An `UPDATE` for an unknown ID is not an SQL error. The functions check `rowcount` to detect this case.
* **Rules in one place:** The database checks the rules, and `explain()` converts its errors into readable messages.

---

# Command-Line Program

Location: `src/week-6/task_manager/main.py`

```python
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
```

---

# Running the Project

The project uses only the standard library. The database file is created automatically in `src/week-6/output/tasks.db`, which is ignored by Git.

## Importing the Week 4 Tasks

The JSON file is created by running the Week 4 project first:

```bash
python src/week-4/task_manager/main.py
```

```text
> python src/week-6/task_manager/main.py import src/week-4/output/tasks.json
Imported tasks: 3

> python src/week-6/task_manager/main.py list
  1 [ ] Week 4: Explain OOP principles (report)
  2 [x] Week 4: Write practice classes (code)
  3 [x] Week 4: Build task manager (code, claude-opus-5, reviewed)
```

## Creating and Completing a Task

```text
> python src/week-6/task_manager/main.py add "Build SQLite database" 6 --ai-model claude-opus-5
  4 [ ] Week 6: Build SQLite database (code, claude-opus-5, not reviewed)

> python src/week-6/task_manager/main.py complete 4
Error: AI-assisted work needs a human review first

> python src/week-6/task_manager/main.py review 4
  4 [ ] Week 6: Build SQLite database (code, claude-opus-5, reviewed)

> python src/week-6/task_manager/main.py complete 4
  4 [x] Week 6: Build SQLite database (code, claude-opus-5, reviewed)
```

The first attempt to complete the task was rejected by the `review_required` constraint.

## Updating, Deleting, and Reporting

```text
> python src/week-6/task_manager/main.py rename 1 "Describe OOP principles"
  1 [ ] Week 4: Describe OOP principles (report)

> python src/week-6/task_manager/main.py delete 2
Deleted task 2

> python src/week-6/task_manager/main.py list --pending
  1 [ ] Week 4: Describe OOP principles (report)

> python src/week-6/task_manager/main.py progress
Week 1: 0/0 Development Environment
Week 2: 0/0 Python Fundamentals
Week 3: 0/0 Data Structures
Week 4: 1/2 Object-Oriented Programming
Week 5: 0/0 Prompt Engineering
Week 6: 1/1 Databases and SQL
Week 7: 0/0 FastAPI
Week 8: 0/0 Capstone Project
```

## Handling Invalid Input

```text
> python src/week-6/task_manager/main.py add "Learn Docker" 9
Error: week must be from 1 to 8

> python src/week-6/task_manager/main.py add "Build task manager" 6
Error: a task with this title already exists

> python src/week-6/task_manager/main.py delete 99
Error: task not found
```

---

# Test Results

The following cases were checked manually. Automated tests are part of Week 8.

| Case | Expected Result | Result |
| ---- | --------------- | ------ |
| Create, read, update, and delete a task | Data is changed correctly | Passed |
| Week outside the program | Clear error message | Passed |
| Empty, missing, or duplicate title | Clear error message | Passed |
| Unknown task type | Clear error message | Passed |
| Complete AI-assisted work without a review | Clear error message | Passed |
| Change or delete an unknown ID | Clear error message | Passed |
| Title that contains SQL code | Stored as normal text | Passed |
| Import with one invalid task | No task is saved | Passed |
| Import of data in the wrong format | Clear error message | Passed |
| Start the program again | Existing data is kept | Passed |

---

# Limitations

* Changing the schema of an existing database requires a manual migration.
* The program has no user accounts or access control.
* SQLite allows only one write operation at a time. This is sufficient for a local tool, but a server database is more suitable for many simultaneous users.

---

# Learning Outcomes

This activity covered the following skills:

* Connecting Python to a SQLite database.
* Implementing CRUD operations with parameterized queries.
* Using transactions to keep data consistent.
* Converting database errors into clear messages.
* Moving existing data from JSON to a database.
* Separating database code from the user interface.

---

# Conclusion

Moving the task manager to SQLite made its rules stronger, because they are now enforced where the data is stored. The database functions are independent of the command line, so they can be used by the web API that is developed in Week 7.

---

# References

* [Python Documentation: sqlite3](https://docs.python.org/3/library/sqlite3.html)
* [Python Documentation: argparse](https://docs.python.org/3/library/argparse.html)
* [SQLite: Appropriate Uses](https://www.sqlite.org/whentouse.html)
