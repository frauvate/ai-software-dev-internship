# OOP Principles Report

## AI-Assisted Software Development Internship

**Week 4 – Object-Oriented Programming in Python: Core Principles**

---

# Objective

The objective of this activity was to understand and apply the four core principles of object-oriented programming: encapsulation, inheritance, polymorphism, and abstraction.

---

# Overview

| Principle | Main Idea | Python Tools |
| --------- | --------- | ------------ |
| Encapsulation | Control how the data of an object is accessed | `_name`, `@property` |
| Inheritance | Build a class on top of an existing one | `class Child(Parent)`, `super()` |
| Polymorphism | Use different objects through the same interface | Method overriding, duck typing |
| Abstraction | Define what an object does, not how it does it | `ABC`, `@abstractmethod` |

---

# Encapsulation

Encapsulation protects an object from invalid changes. Python does not block access to attributes, so it relies on naming conventions:

| Name | Meaning |
| ---- | ------- |
| `name` | Public; can be used anywhere |
| `_name` | Internal; should not be used outside the class and its subclasses |
| `__name` | Name mangling; Python stores it as `_ClassName__name` to avoid conflicts in subclasses |

A property provides controlled access while keeping the simple attribute syntax:

```python
class Course:
    def __init__(self, week):
        self.week = week  # Uses the setter below

    @property
    def week(self):
        return self._week

    @week.setter
    def week(self, value):
        if not 1 <= value <= 8:
            raise ValueError("week must be from 1 to 8")
        self._week = value

course = Course(4)
print(course.week)  # Output: 4
# course.week = 9   # ValueError: week must be from 1 to 8
```

A property without a setter is read-only.

---

# Inheritance

A child class receives the attributes and methods of its parent class. It can add new ones or override existing ones. `super()` calls the parent version of a method:

```python
class Report:
    def __init__(self, title):
        self.title = title

    def summary(self):
        return self.title

class WeeklyReport(Report):
    def __init__(self, title, week):
        super().__init__(title)
        self.week = week

    def summary(self):
        return f"Week {self.week}: {super().summary()}"

print(WeeklyReport("OOP", 4).summary())  # Output: Week 4: OOP
```

Inheritance describes an **"is a"** relationship: a weekly report is a report. For a **"has a"** relationship, storing one object inside another is more suitable. This approach is called **composition**.

---

# Polymorphism

Polymorphism allows the same method call to produce different behavior depending on the object. The calling code does not need `if` statements to check the type.

Python also supports **duck typing**: an object can be used if it has the required method, even without a shared parent class.

```python
class MarkdownFile:
    def export(self):
        return "# Title"

class TextFile:
    def export(self):
        return "Title"

for document in [MarkdownFile(), TextFile()]:
    print(document.export())
```

---

# Abstraction

An abstract base class defines a common interface. It cannot be used to create objects directly, and a subclass can only be instantiated after it implements all abstract methods.

```python
from abc import ABC, abstractmethod

class Exporter(ABC):
    @abstractmethod
    def export(self):
        """Return the exported text."""

# Exporter()  # TypeError: the class is abstract
```

This reveals a missing method when the object is created, instead of later when the method is called.

---

# Hands-On Practice Script

The script applies all four principles to simulated AI assistants. The model names are real, but the answers are fixed text and no API requests are sent. Real API communication is the subject of Week 5.

Location: `src/week-4/oop_principles_practice.py`

```python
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
```

Execution of the script from the repository root:

```bash
python src/week-4/oop_principles_practice.py
```

Output:

```text
[claude-sonnet-5] Explanation of 'inheritance'
  Requests left: 1
[gpt-5.6-terra] Python review of 'inheritance'
  Requests left: 0
RuntimeError: gpt-5.6-terra: request limit reached
AttributeError: requests_left is read-only
TypeError: Assistant is abstract
```

## Where Each Principle Appears

* **Encapsulation:** `_requests_used` is only changed by `ask()`, and `requests_left` is read-only.
* **Inheritance:** Both assistants reuse the request limit logic of `Assistant`.
* **Polymorphism:** The loop calls `ask()` in the same way for every assistant.
* **Abstraction:** `Assistant` requires `_answer()` but leaves its implementation to the subclasses.

---

# Learning Outcomes

This activity covered the following skills:

* Protecting object data with internal attributes and properties.
* Extending classes with inheritance and `super()`.
* Overriding methods to create polymorphic behavior.
* Defining interfaces with abstract base classes.
* Distinguishing "is a" relationships from "has a" relationships.

---

# Conclusion

The four principles support each other. Abstraction defines the interface, inheritance shares common logic, polymorphism allows objects to be used in the same way, and encapsulation keeps their data valid. The mini-project applies these principles to a practical problem.

---

# References

* [Python Tutorial: Inheritance](https://docs.python.org/3/tutorial/classes.html#inheritance)
* [Python Documentation: abc](https://docs.python.org/3/library/abc.html)
* [Python Documentation: property](https://docs.python.org/3/library/functions.html#property)
