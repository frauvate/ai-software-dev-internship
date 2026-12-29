# fastapi_practice.py
"""Practice routes, path parameters, query parameters, and status codes."""

from fastapi import FastAPI, HTTPException

app = FastAPI(title="FastAPI Practice")

TOPICS = {
    4: "Object-Oriented Programming",
    5: "Prompt Engineering",
    6: "Databases and SQL",
    7: "FastAPI",
}


@app.get("/")
def read_root():
    """Return a welcome message."""
    return {"message": "FastAPI is running"}


@app.get("/topics")
def list_topics(search: str = "", limit: int = 10):
    """Return topics. Both arguments are optional query parameters."""
    matches = [
        {"week": week, "topic": topic}
        for week, topic in TOPICS.items()
        if search.lower() in topic.lower()
    ]
    return matches[:limit]


@app.get("/topics/{week}")
def read_topic(week: int):
    """Return one topic. The week is a path parameter."""
    if week not in TOPICS:
        raise HTTPException(status_code=404, detail="topic not found")
    return {"week": week, "topic": TOPICS[week]}
