# Capstone Architecture Report

## AI-Assisted Software Development Internship

**Week 8 – Capstone Project & Wrap-up: System Architecture**

---

# Objective

The objective of the capstone project was to combine the topics of the internship in one complete application. The **Internship Task Assistant** manages internship tasks and uses an AI model to suggest steps for them.

This report describes the requirements, the structure of the system, and the main design decisions.

---

# Requirements

1. Users can create, filter, complete, and delete tasks in a web browser.
2. The application shows the progress of every internship week.
3. An AI model can suggest steps for a task.
4. AI suggestions are saved only after a person selects them.
5. AI-assisted tasks can be completed only after a human review.
6. The application remains usable when the AI service is not available.

Requirements 4 and 5 follow the **Human-in-the-Loop** guideline of the learning agreement.

---

# System Overview

```text
Browser (HTML, CSS, JavaScript)
        |
        | HTTP and JSON
        v
FastAPI routes ----> Pydantic models (validation)
        |
        +----> database.py ----> SQLite
        |
        +----> ai.py ----------> Gemini API
```

| File | Responsibility | Based on |
| ---- | -------------- | -------- |
| `app/static/` | User interface | New |
| `app/main.py` | Routes and error handling | Week 7 |
| `app/models.py` | Input and output models | Week 7 |
| `app/ai.py` | Prompt, AI requests, and answer validation | Week 5 |
| `app/database.py`, `app/schema.sql` | Data and rules | Weeks 6 and 7 |
| `tests/` | Automated tests | New |

---

# Database

```text
weeks 1 ─── n tasks 1 ─── n steps
```

The new `steps` table stores the steps of a task. The `source` column records whether a step was suggested by AI (`ai`) or written by a person (`person`). `ON DELETE CASCADE` removes the steps when their task is deleted.

---

# From Suggestion to Saved Step

```text
1. The user selects "Suggest steps"
2. The server sends the title, type, and topic to the Gemini API
3. The server validates the JSON answer
4. The browser displays the suggestions        (nothing is saved)
5. The user selects useful suggestions
6. The browser sends only the selected steps
7. The server saves them in the database
```

Requesting and saving are separate endpoints. A suggestion therefore cannot reach the database without a second request.

![AI suggestions before a person has selected them](images/suggestions.png)

The screenshot shows an answer from the real Gemini API. The checkboxes are empty at first, so accepting a suggestion is always an active decision.

---

# Design Decisions

| Decision | Reason |
| -------- | ------ |
| Plain HTML, CSS, and JavaScript | No additional framework or build step is needed |
| Second AI model | The first model was often overloaded during the tests in Week 5 |
| Demo mode with fixed suggestions | The application can be presented without a key or internet connection |
| Text inserted with `textContent` | Task titles and AI answers cannot be executed as HTML |
| Validation errors without the input | Fixes the server error with invalid Unicode characters found in Week 7 |

## Handling AI Problems

| Problem | Reaction |
| ------- | -------- |
| Timeout, rate limit, or overload | The second model is used |
| Both models are unavailable | `502` and a request to try again later |
| Invalid answer format | `502`; the answer is not displayed |
| Missing API key | `503`; all other functions still work |

`gemini-3.6-flash` is used first and `gemini-3.5-flash-lite` second. In a manual test, the first model did not respond in time and the second one provided the suggestions after 26 seconds in total.

---

# Deployment

The application is deployed locally with Uvicorn. It was not published on the internet for two reasons:

* It has no login, so anyone could read and change the data.
* The terms of the Gemini API require the paid service for applications offered to users in the European Economic Area, Switzerland, or the United Kingdom.

The installation is described in the [project README](../src/week-8/README.md).

---

# Limitations

* Tasks can be edited through the API but not yet on the web page.
* A review records only that it happened, not who performed it or what was checked.
* The quality of the suggestions was checked only in single manual tests.
* Waiting for the AI service can take up to about one minute when both models are slow.

---

# Learning Outcomes

This activity covered the following skills:

* Turning requirements into an application structure.
* Combining a web page, an API, a database, and an AI service.
* Designing a workflow in which a person controls AI output.
* Planning for failures of an external service.
* Reusing and extending earlier code.

---

# Conclusion

The capstone project shows how the individual topics of the internship work together. Its most important design decision is the separation between suggesting and saving, because it makes human control a fixed part of the application.
