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
