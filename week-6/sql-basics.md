# SQL Basics Report

## AI-Assisted Software Development Internship

**Week 6 – Relational Databases and SQL Integration: SQL Statements**

---

# Objective

The objective of this activity was to practice Structured Query Language (SQL). This report covers creating tables, inserting, reading, updating, and deleting data, combining tables, and protecting queries against SQL injection.

---

# Overview of Statements

| Statement | Purpose | CRUD Operation |
| --------- | ------- | -------------- |
| `CREATE TABLE` | Defines a table | – |
| `INSERT` | Adds rows | Create |
| `SELECT` | Reads rows | Read |
| `UPDATE` | Changes rows | Update |
| `DELETE` | Removes rows | Delete |

SQL describes **which** data is needed. The database decides how to find it.

---

# Creating a Table

```sql
CREATE TABLE study_sessions (
    id      INTEGER PRIMARY KEY,
    week_id INTEGER NOT NULL REFERENCES weeks (id),
    title   TEXT NOT NULL,
    minutes INTEGER NOT NULL CHECK (minutes > 0)
);
```

SQLite assigns a value to an `INTEGER PRIMARY KEY` column automatically if none is given.

---

# Inserting and Reading Data

```sql
INSERT INTO study_sessions (week_id, title, minutes)
VALUES (4, 'Classes', 90);

SELECT title, minutes
FROM study_sessions
WHERE minutes >= 75
ORDER BY minutes DESC;
```

| Clause | Purpose |
| ------ | ------- |
| `WHERE` | Filters rows |
| `ORDER BY` | Sorts the result |
| `LIMIT` | Restricts the number of rows |
| `GROUP BY` | Combines rows into groups |

Without `ORDER BY`, the order of the rows is not guaranteed.

---

# Updating and Deleting Data

```sql
UPDATE study_sessions SET minutes = 105 WHERE title = 'Classes';

DELETE FROM study_sessions WHERE minutes < 75;
```

**Without a `WHERE` clause, these statements affect every row in the table.** Running a `SELECT` with the same condition first is a simple way to check which rows will be changed.

---

# Combining Tables

A `JOIN` combines related rows from two tables:

```sql
SELECT weeks.topic, study_sessions.title
FROM study_sessions
JOIN weeks ON weeks.id = study_sessions.week_id;
```

| Type | Result |
| ---- | ------ |
| `JOIN` (`INNER JOIN`) | Only rows with a match in both tables |
| `LEFT JOIN` | All rows from the left table, even without a match |

`LEFT JOIN` is important for progress reports, because a week without tasks should still be displayed.

---

# Aggregate Functions

Functions such as `COUNT()`, `SUM()`, and `AVG()` calculate one value from several rows:

```sql
SELECT weeks.topic, COALESCE(SUM(study_sessions.minutes), 0)
FROM weeks
LEFT JOIN study_sessions ON study_sessions.week_id = weeks.id
GROUP BY weeks.id;
```

`SUM()` returns `NULL` if a group has no values. `COALESCE()` replaces it with `0`.

`NULL` means that a value is missing. It is compared with `IS NULL`, because `= NULL` is never true.

---

# SQL Injection

SQL injection happens when user input becomes part of the SQL code:

```python
# Unsafe: the input can change the query
sql = f"SELECT title FROM study_sessions WHERE title = '{user_input}'"

# Safe: the value is sent separately from the SQL code
sql = "SELECT title FROM study_sessions WHERE title = ?"
connection.execute(sql, (user_input,))
```

With the input `x' OR '1'='1`, the condition of the unsafe query is always true, so it returns every row. The parameterized query searches for this exact text and finds nothing.

Placeholders can only be used for values, not for table or column names.

---

# Hands-On Practice Script

The script uses a database in memory, so it does not create a file and always starts with the same data.

Location: `src/week-6/sql_practice.py`

```python
# sql_practice.py
"""Practice basic SQL statements with a temporary in-memory database."""

import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE weeks (
    id    INTEGER PRIMARY KEY,
    topic TEXT NOT NULL
);

CREATE TABLE study_sessions (
    id      INTEGER PRIMARY KEY,
    week_id INTEGER NOT NULL REFERENCES weeks (id),
    title   TEXT NOT NULL,
    minutes INTEGER NOT NULL CHECK (minutes > 0)
);
"""

WEEKS = [(4, "OOP"), (5, "LLM APIs"), (6, "Databases")]
SESSIONS = [
    (4, "Classes", 90),
    (4, "Inheritance", 60),
    (5, "Prompt design", 75),
    (5, "API client", 120),
]


def show(connection, title, sql, parameters=()):
    """Run a query and print the title and all rows."""
    print(f"--- {title} ---")
    for row in connection.execute(sql, parameters):
        print(row)
    print()


def main():
    """Run the practice examples."""
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(SCHEMA)

        # INSERT: the ? placeholders keep the values separate from the SQL
        connection.executemany("INSERT INTO weeks VALUES (?, ?)", WEEKS)
        connection.executemany(
            "INSERT INTO study_sessions (week_id, title, minutes) "
            "VALUES (?, ?, ?)",
            SESSIONS,
        )
        connection.commit()

        show(
            connection,
            "Sessions of at least 75 minutes",
            "SELECT title, minutes FROM study_sessions "
            "WHERE minutes >= ? ORDER BY minutes DESC",
            (75,),
        )
        show(
            connection,
            "INNER JOIN with weeks",
            "SELECT weeks.topic, study_sessions.title FROM study_sessions "
            "JOIN weeks ON weeks.id = study_sessions.week_id "
            "ORDER BY study_sessions.id",
        )
        show(
            connection,
            "LEFT JOIN: total minutes for every week",
            "SELECT weeks.topic, COUNT(study_sessions.id), "
            "COALESCE(SUM(study_sessions.minutes), 0) FROM weeks "
            "LEFT JOIN study_sessions ON study_sessions.week_id = weeks.id "
            "GROUP BY weeks.id ORDER BY weeks.id",
        )

        # UPDATE and DELETE affect every row unless WHERE limits them
        updated = connection.execute(
            "UPDATE study_sessions SET minutes = minutes + 15 WHERE title = ?",
            ("Classes",),
        )
        deleted = connection.execute(
            "DELETE FROM study_sessions WHERE minutes < ?", (75,)
        )
        connection.commit()
        print(f"Updated: {updated.rowcount}, deleted: {deleted.rowcount}\n")

        # The database rejects rows that break the rules of the schema
        for week_id, minutes in [(99, 30), (6, -5)]:
            try:
                connection.execute(
                    "INSERT INTO study_sessions (week_id, title, minutes) "
                    "VALUES (?, 'Invalid', ?)",
                    (week_id, minutes),
                )
            except sqlite3.IntegrityError as error:
                print(f"IntegrityError: {error}")

        # SQL injection: the input changes the meaning of an unsafe query
        user_input = "x' OR '1'='1"
        unsafe = (
            "SELECT title FROM study_sessions "
            f"WHERE title = '{user_input}'"
        )
        safe = "SELECT title FROM study_sessions WHERE title = ?"
        print(f"\nUnsafe query: {connection.execute(unsafe).fetchall()}")
        result = connection.execute(safe, (user_input,)).fetchall()
        print(f"Parameterized query: {result}")


if __name__ == "__main__":
    main()
```

Execution of the script from the repository root:

```bash
python src/week-6/sql_practice.py
```

Output:

```text
--- Sessions of at least 75 minutes ---
('API client', 120)
('Classes', 90)
('Prompt design', 75)

--- INNER JOIN with weeks ---
('OOP', 'Classes')
('OOP', 'Inheritance')
('LLM APIs', 'Prompt design')
('LLM APIs', 'API client')

--- LEFT JOIN: total minutes for every week ---
('OOP', 2, 150)
('LLM APIs', 2, 195)
('Databases', 0, 0)

Updated: 1, deleted: 1

IntegrityError: FOREIGN KEY constraint failed
IntegrityError: CHECK constraint failed: minutes > 0

Unsafe query: [('Classes',), ('Prompt design',), ('API client',)]
Parameterized query: []
```

## Key Observations

* The `LEFT JOIN` shows the week "Databases" with zero sessions. An `INNER JOIN` would leave it out.
* `rowcount` shows how many rows were changed.
* The invalid rows were rejected by the database, not by Python code.
* The unsafe query returned all remaining sessions, while the parameterized query returned none.

---

# Learning Outcomes

This activity covered the following skills:

* Creating tables with suitable data types and constraints.
* Filtering, sorting, and grouping data.
* Limiting `UPDATE` and `DELETE` with `WHERE`.
* Choosing between `INNER JOIN` and `LEFT JOIN`.
* Handling `NULL` values.
* Preventing SQL injection with parameterized queries.

---

# Conclusion

A small number of SQL statements covers most everyday database work. Parameterized queries are essential whenever a value comes from outside the program. The next report uses these statements in a complete application.

---

# References

* [SQLite: SQL Language](https://www.sqlite.org/lang.html)
* [Python Documentation: sqlite3 placeholders](https://docs.python.org/3/library/sqlite3.html#how-to-use-placeholders-to-bind-values-in-sql-queries)
