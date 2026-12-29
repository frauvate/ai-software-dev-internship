# fakes.py
"""Replacements for objects that would need a network connection."""


class FakeResponse:
    """A small replacement for a response of the requests library."""

    def __init__(self, status_code=200, content=""):
        self.status_code = status_code
        self.ok = status_code < 400
        self._content = content

    def json(self):
        """Return the content in the format of the Gemini API."""
        return {"choices": [{"message": {"content": self._content}}]}
