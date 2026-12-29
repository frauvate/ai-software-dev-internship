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
