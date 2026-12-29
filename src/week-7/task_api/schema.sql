-- schema.sql
-- Tables for the task API, based on the Week 6 project

CREATE TABLE IF NOT EXISTS weeks (
    id    INTEGER PRIMARY KEY CHECK (id BETWEEN 1 AND 8),
    topic TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tasks (
    -- AUTOINCREMENT prevents the ID of a deleted task from being reused
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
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
