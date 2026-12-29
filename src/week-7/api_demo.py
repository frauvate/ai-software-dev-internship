# api_demo.py
"""Send example requests to the running task API."""

import sys

import requests

BASE_URL = "http://127.0.0.1:8000"


def call(method, path, body=None):
    """Send a request, print the result, and return the response."""
    response = requests.request(method, BASE_URL + path, json=body, timeout=5)
    print(f"{method} {path} -> {response.status_code}")
    if response.content:
        print(f"  {response.json()}")
    return response


def main():
    """Create, review, complete, and delete one task."""
    task = {
        "title": "API demonstration",
        "week": 7,
        "ai_model": "claude-opus-5",
    }
    created = call("POST", "/tasks", task)
    if created.status_code != 201:
        sys.exit("The demonstration task could not be created")
    path = created.headers["Location"]

    call("POST", "/tasks", task)  # The title already exists
    call("POST", f"{path}/complete")  # The review is missing
    call("POST", f"{path}/review")
    call("POST", f"{path}/complete")
    call("GET", "/tasks?week=7&done=true")
    call("POST", "/tasks", {"title": "Invalid week", "week": 9})
    call("DELETE", path)
    call("GET", path)


if __name__ == "__main__":
    try:
        main()
    except requests.ConnectionError:
        sys.exit("Error: start the API before running this script")
