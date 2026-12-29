# Exception Handling Report

## AI-Assisted Software Development Internship

**Week 3 – Advanced Python & Core Data Structures: Error and Exception Handling**

---

# Objective

The objective of this activity was to handle errors that occur while a program is running. Without exception handling, one missing file or invalid value can stop the entire program.

This report covers `try`, `except`, `else`, and `finally` blocks, the `raise` statement, and custom exception classes.

---

# Syntax Errors and Exceptions

* A **syntax error** means that Python cannot understand the code. It must be corrected before the program can run.
* An **exception** occurs during execution, even though the syntax is valid.

| Exception | Typical Cause |
| --------- | ------------- |
| `ValueError` | Correct type but unsuitable value, such as `int("abc")` |
| `TypeError` | Unsupported type, such as `"5" + 5` |
| `KeyError` | Missing dictionary key |
| `IndexError` | List index out of range |
| `ZeroDivisionError` | Division by zero |
| `FileNotFoundError` | Opening a file that does not exist |

---

# Handling Exceptions

```python
def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("Cannot divide by zero.")
    else:
        print(f"Result: {result}")
    finally:
        print("Finished.")

divide(10, 2)  # Prints "Result: 5.0" and "Finished."
divide(10, 0)  # Prints "Cannot divide by zero." and "Finished."
```

| Block | When It Runs |
| ----- | ------------ |
| `try` | Always; contains the code that may fail |
| `except` | Only if a matching exception occurs |
| `else` | Only if the `try` block completes without an exception |
| `finally` | Whether or not an exception occurred; used for cleanup |

## Catching Specific Exceptions

A bare `except:` also catches unrelated problems, including `KeyboardInterrupt`, and can hide bugs:

```python
# Not recommended: hides every type of error
try:
    age = int(user_input)
except:
    age = 0

# Recommended: handles only the expected error
try:
    age = int(user_input)
except ValueError:
    print("Please enter a whole number.")
```

`except` blocks are checked from top to bottom, so specific exceptions must be placed before more general ones.

---

# Raising Exceptions

A function can use `raise` to report that it cannot continue:

```python
def set_age(age):
    if age < 0:
        raise ValueError("age cannot be negative")
    return age
```

When one exception is converted into another, `raise ... from error` keeps the original cause in the traceback, which makes debugging easier.

---

# Custom Exceptions

A custom exception is a class that inherits from `Exception`. Classes and inheritance are covered in Week 4, but the basic form is short:

```python
class SettingsError(Exception):
    """Base class for all errors related to request settings."""
```

Custom exceptions give errors meaningful names. A shared base class also lets the caller handle a group of related errors with a single `except` block.

---

# Hands-On Practice Script

The script checks JSON files that contain settings for an AI model request. It validates the settings locally and does not send any API requests. The supported models and token limit are choices made for this exercise, not limits set by the providers.

The exceptions form the following hierarchy:

```text
Exception
└── SettingsError
    ├── UnsupportedModelError
    └── TokenLimitError
```

Location: `src/week-3/exceptions_practice.py`

```python
# exceptions_practice.py
"""Validate AI request settings using built-in and custom exceptions."""

import json
import tempfile
from pathlib import Path

SUPPORTED_MODELS = {"claude-opus-5", "claude-sonnet-5", "gpt-5.6-sol"}
MAX_OUTPUT_TOKENS = 4096  # Limit chosen for this exercise


class SettingsError(Exception):
    """Base class for all errors related to request settings."""


class UnsupportedModelError(SettingsError):
    """Raised when the requested model is not in the supported list."""

    def __init__(self, model):
        super().__init__(f"unsupported model: {model}")
        self.model = model


class TokenLimitError(SettingsError):
    """Raised when the output token limit is not a valid number."""


def load_settings(path):
    """Read a JSON settings file and return its validated content."""
    try:
        with open(path, "r", encoding="utf-8") as file:
            settings = json.load(file)
    except FileNotFoundError as error:
        raise SettingsError(f"file not found: {Path(path).name}") from error
    except json.JSONDecodeError as error:
        raise SettingsError(f"invalid JSON on line {error.lineno}") from error

    validate_settings(settings)
    return settings


def validate_settings(settings):
    """Raise a SettingsError subclass if a setting is not acceptable."""
    if not isinstance(settings, dict):
        raise SettingsError("settings must be a JSON object")

    model = settings.get("model")
    if model not in SUPPORTED_MODELS:
        raise UnsupportedModelError(model)

    max_tokens = settings.get("max_tokens")
    # type() is used because isinstance(True, int) is also True
    if type(max_tokens) is not int or not 1 <= max_tokens <= MAX_OUTPUT_TOKENS:
        raise TokenLimitError(
            f"max_tokens must be an integer from 1 to {MAX_OUTPUT_TOKENS}"
        )


def check_file(path):
    """Load one settings file and report the result."""
    print(f"Checking {path.name}")
    try:
        settings = load_settings(path)
    except UnsupportedModelError as error:
        print(f"  Model problem: {error}")
        print(f"  Supported models: {sorted(SUPPORTED_MODELS)}")
    except SettingsError as error:
        print(f"  Settings problem: {error}")
    else:
        print(f"  Valid settings for {settings['model']}")
    finally:
        print("  Check finished")


def main():
    """Create example files in a temporary folder and check each one."""
    examples = {
        "valid.json": '{"model": "claude-opus-5", "max_tokens": 1024}',
        "old_model.json": '{"model": "gpt-4", "max_tokens": 1024}',
        "bad_limit.json": '{"model": "gpt-5.6-sol", "max_tokens": -5}',
        "broken.json": '{"model": "claude-sonnet-5",',
    }
    with tempfile.TemporaryDirectory() as folder:
        for name, content in examples.items():
            (Path(folder) / name).write_text(content, encoding="utf-8")
        for name in [*examples, "missing.json"]:
            check_file(Path(folder) / name)


if __name__ == "__main__":
    main()
```

Execution of the script from the repository root:

```bash
python src/week-3/exceptions_practice.py
```

Output:

```text
Checking valid.json
  Valid settings for claude-opus-5
  Check finished
Checking old_model.json
  Model problem: unsupported model: gpt-4
  Supported models: ['claude-opus-5', 'claude-sonnet-5', 'gpt-5.6-sol']
  Check finished
Checking bad_limit.json
  Settings problem: max_tokens must be an integer from 1 to 4096
  Check finished
Checking broken.json
  Settings problem: invalid JSON on line 1
  Check finished
Checking missing.json
  Settings problem: file not found: missing.json
  Check finished
```

## Key Observations

* All five files were checked even though four of them caused an error.
* `UnsupportedModelError` is caught first because it needs a more detailed message. The other errors are handled by the `SettingsError` block.
* `FileNotFoundError` and `JSONDecodeError` are converted into `SettingsError`, so the caller only needs to know about one family of exceptions.
* The message "Check finished" is printed every time because it is in the `finally` block.

---

# Learning Outcomes

This activity covered the following skills:

* Distinguishing syntax errors from runtime exceptions.
* Using `try`, `except`, `else`, and `finally` for their intended purposes.
* Catching specific exceptions instead of using a bare `except`.
* Raising exceptions with clear messages.
* Preserving the original cause with `raise ... from`.
* Creating a hierarchy of custom exceptions.

---

# Conclusion

Exception handling does not prevent errors, but it lets a program respond to them in a controlled way. Clear and specific exceptions also make problems easier to find. The custom exception classes used here introduce the idea of inheritance, which is the main subject of Week 4.

---

# References

* [Python Tutorial: Errors and Exceptions](https://docs.python.org/3/tutorial/errors.html)
* [Python Documentation: Built-in Exceptions](https://docs.python.org/3/library/exceptions.html)
