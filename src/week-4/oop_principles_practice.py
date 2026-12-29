# oop_principles_practice.py
"""Practice the four OOP principles with simulated AI assistants."""

from abc import ABC, abstractmethod


class Assistant(ABC):
    """Abstract base class for all assistants."""

    def __init__(self, model, request_limit):
        self.model = model
        self._request_limit = request_limit
        self._requests_used = 0

    @property
    def requests_left(self):
        """Return the number of remaining requests (read-only)."""
        return self._request_limit - self._requests_used

    def ask(self, prompt):
        """Check the request limit and return a formatted answer."""
        if self.requests_left == 0:
            raise RuntimeError(f"{self.model}: request limit reached")
        self._requests_used += 1
        return f"[{self.model}] {self._answer(prompt)}"

    @abstractmethod
    def _answer(self, prompt):
        """Return the answer text. Each subclass must implement this."""


class ExplainingAssistant(Assistant):
    """Simulates an assistant that explains a topic."""

    def _answer(self, prompt):
        return f"Explanation of '{prompt}'"


class ReviewingAssistant(Assistant):
    """Simulates an assistant that reviews code in one language."""

    def __init__(self, model, request_limit, language):
        super().__init__(model, request_limit)
        self.language = language

    def _answer(self, prompt):
        return f"{self.language} review of '{prompt}'"


def main():
    """Run the practice examples."""
    assistants = [
        ExplainingAssistant("claude-sonnet-5", request_limit=2),
        ReviewingAssistant("gpt-5.6-terra", 1, language="Python"),
    ]

    # Polymorphism: the same call works for every subclass
    for assistant in assistants:
        print(assistant.ask("inheritance"))
        print(f"  Requests left: {assistant.requests_left}")

    # Encapsulation: the limit is enforced and the property is read-only
    try:
        assistants[1].ask("polymorphism")
    except RuntimeError as error:
        print(f"RuntimeError: {error}")

    try:
        assistants[1].requests_left = 100
    except AttributeError:
        print("AttributeError: requests_left is read-only")

    # Abstraction: the base class cannot be used directly
    try:
        Assistant("claude-opus-5", request_limit=1)
    except TypeError:
        print("TypeError: Assistant is abstract")


if __name__ == "__main__":
    main()
