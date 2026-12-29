# Internship Task Assistant

A local web application for managing the tasks of an 8-week internship. An AI model can suggest steps for a task, but a person decides which suggestions are saved.

![Task with AI suggestions](../../week-8/images/suggestions.png)

## Features

* Create, filter, complete, and delete tasks
* Progress of every week
* Step suggestions from the Gemini API
* Required human review for AI-assisted tasks
* REST API with interactive documentation

## Requirements

* Python 3.11 or later
* A Gemini API key for real suggestions (optional)

## Installation

Run these commands from the root folder of the repository in Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

To use real suggestions, copy `.env.example` to `.env` and add the value of `GEMINI_API_KEY`. The file must not be committed.

## Running the Application

```powershell
python -m uvicorn app.main:app --app-dir src/week-8
```

| Address | Content |
| ------- | ------- |
| `http://127.0.0.1:8000` | Web page |
| `http://127.0.0.1:8000/docs` | API documentation |

### Demo Mode

Demo mode uses fixed suggestions, so it needs no key or internet connection:

```powershell
$env:AI_DEMO = "1"
python -m uvicorn app.main:app --app-dir src/week-8
```

## Configuration

| Variable | Purpose | Default |
| -------- | ------- | ------- |
| `GEMINI_API_KEY` | Access to the Gemini API | Not set |
| `AI_DEMO` | `1` activates fixed suggestions | Not set |
| `TASKS_DATABASE` | Path of the database file | `src/week-8/output/tasks.db` |

## API Overview

| Method | Address | Purpose |
| ------ | ------- | ------- |
| `GET`, `POST` | `/tasks` | List or create tasks |
| `GET`, `PUT`, `DELETE` | `/tasks/{task_id}` | Read, replace, or delete a task |
| `POST` | `/tasks/{task_id}/review` | Record a human review |
| `POST` | `/tasks/{task_id}/complete` | Complete a task |
| `GET`, `POST` | `/tasks/{task_id}/steps` | List or save steps |
| `PUT` | `/tasks/{task_id}/steps/{step_id}` | Change the status of a step |
| `POST` | `/tasks/{task_id}/suggestions` | Request suggestions without saving them |
| `GET` | `/progress` | Show the progress of every week |

## Running the Tests

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest src/week-8
```

The tests use a temporary database and never contact the real AI service.

## Privacy and Security

* The title, type, and week topic of a task are sent to Google when suggestions are requested. Google can use content from the free tier to improve its products, so private information should not be entered.
* The application has no login. It is intended only for local use and should not be published on the internet.
