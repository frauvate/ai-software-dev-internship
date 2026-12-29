# REST and FastAPI Report

## AI-Assisted Software Development Internship

**Week 7 – Web Development with FastAPI: REST Principles and Routes**

---

# Objective

The objective of this activity was to understand how web APIs are designed and to create the first routes with FastAPI. In Week 5, an existing API was called from Python. In this week, the API itself is developed.

---

# REST Principles

REST is a style for designing web APIs. Its main ideas are:

* **Resources:** The API provides things such as tasks, and each one has its own address, for example `/tasks/5`.
* **HTTP methods:** The method describes the action, so the address does not need a verb.
* **Stateless requests:** Each request contains all the information the server needs to process it.
* **Representations:** Data is exchanged in a common format, usually JSON.

| Method | Purpose | Example | Idempotent |
| ------ | ------- | ------- | ---------- |
| `GET` | Read data | `GET /tasks` | Yes |
| `POST` | Create data or start an action | `POST /tasks` | No |
| `PUT` | Replace existing data | `PUT /tasks/5` | Yes |
| `DELETE` | Remove data | `DELETE /tasks/5` | Yes |

**Idempotent** means that sending the same request several times has the same effect on the server as sending it once. A client can therefore repeat such a request safely after a connection problem.

---

# Status Codes

The first digit shows the type of the result: `2xx` means success, `4xx` is a problem with the request, and `5xx` is a problem on the server.

| Code | Name | Use in the Project |
| ---- | ---- | ------------------ |
| `200` | OK | Data was read or changed |
| `201` | Created | A task was created |
| `204` | No Content | A task was deleted |
| `404` | Not Found | The task does not exist |
| `409` | Conflict | The request breaks a rule, such as a missing review |
| `422` | Unprocessable Content | The input is not valid |

---

# Introduction to FastAPI

FastAPI is a Python framework for web APIs. It uses type hints to:

* convert and validate input,
* convert output to JSON,
* generate interactive documentation.

FastAPI defines the application, while **Uvicorn** is the server that receives the HTTP requests and passes them to it.

---

# Path and Query Parameters

| Type | Position | Typical Use | Example |
| ---- | -------- | ----------- | ------- |
| Path parameter | Part of the address | Identifies one resource | `/topics/7` |
| Query parameter | After `?` | Filters, sorts, or limits | `/topics?search=data&limit=5` |

FastAPI recognizes a path parameter by its name in the route. Other simple arguments are query parameters. An argument with a default value is optional.

---

# Hands-On Practice Script

Location: `src/week-7/fastapi_practice.py`

```python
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
```

Start the server from the repository root:

```bash
python -m uvicorn fastapi_practice:app --app-dir src/week-7 --reload
```

* `fastapi_practice` is the name of the file, and `app` is the name of the object inside it.
* `--app-dir` tells Uvicorn where the file is located.
* `--reload` restarts the server after a code change. It is intended only for development.

The server is stopped with `Ctrl + C`.

## Results

| Request | Status Code | Response |
| ------- | ----------- | -------- |
| `GET /` | `200` | `{"message":"FastAPI is running"}` |
| `GET /topics/7` | `200` | `{"week":7,"topic":"FastAPI"}` |
| `GET /topics?search=a&limit=1` | `200` | `[{"week":4,"topic":"Object-Oriented Programming"}]` |
| `GET /topics/1` | `404` | `{"detail":"topic not found"}` |
| `GET /topics/x` | `422` | Message that the input must be an integer |

The last request was rejected before `read_topic()` was called, because the type hint `week: int` does not allow the text `x`.

---

# Automatic Documentation

FastAPI creates a description of the API in the OpenAPI format and uses it for two pages:

* `/docs` – Swagger UI, where requests can be sent directly from the browser
* `/redoc` – ReDoc, a page designed for reading

The docstrings of the functions appear as descriptions in both pages.

---

# Learning Outcomes

This activity covered the following skills:

* Explaining the main ideas of REST.
* Choosing suitable HTTP methods and status codes.
* Creating a FastAPI application and running it with Uvicorn.
* Distinguishing path parameters from query parameters.
* Using type hints for validation.
* Opening the automatic API documentation.

---

# Conclusion

FastAPI requires little code for a working API because it uses information that is already present in the type hints. The next report explains how more complex input is validated.

---

# References

* [FastAPI: First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/)
* [FastAPI: Query Parameters](https://fastapi.tiangolo.com/tutorial/query-params/)
* [MDN: HTTP Request Methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods)
* [MDN: HTTP Status Codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)
