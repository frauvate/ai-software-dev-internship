# Classes and Objects Report

## AI-Assisted Software Development Internship

**Week 4 – Object-Oriented Programming in Python: Classes and Objects**

---

# Objective

The objective of this activity was to move from procedural programming to object-oriented programming (OOP). In the previous weeks, data was stored in variables and dictionaries, while separate functions processed it. OOP combines data and the related behavior in a single unit.

This report covers classes, objects, the `__init__` constructor, attributes, methods, and special methods.

---

# From Procedural to Object-Oriented Code

In procedural code, the data and the function are separate:

```python
session = {"topic": "Classes", "minutes": 60}

def extend(session, extra_minutes):
    session["minutes"] += extra_minutes

extend(session, 30)
```

In object-oriented code, they belong together:

```python
class StudySession:
    def __init__(self, topic, minutes):
        self.topic = topic
        self.minutes = minutes

    def extend(self, extra_minutes):
        self.minutes += extra_minutes

session = StudySession("Classes", 60)
session.extend(30)
print(session.minutes)  # Output: 90
```

Classes are not always the better choice. A function is enough for a simple calculation, while a class is useful when data and behavior are closely connected.

---

# Basic Terminology

| Term | Meaning | Example |
| ---- | ------- | ------- |
| Class | A blueprint for creating objects | `StudySession` |
| Object (instance) | A concrete item created from a class | `session` |
| Attribute | Data stored in an object or class | `session.minutes` |
| Method | A function defined inside a class | `session.extend(30)` |

According to PEP 8, class names use the **CapWords** convention (`StudySession`), while attributes and methods use **snake_case**.

---

# The Constructor and `self`

`__init__` runs automatically when an object is created and sets its initial attributes. It is commonly called the constructor, although the object already exists when `__init__` runs.

`self` refers to the current object. Python passes it automatically, so these two calls are equivalent:

```python
session.extend(10)
StudySession.extend(session, 10)
```

---

# Instance and Class Attributes

* **Instance attributes** are set through `self` and are separate for each object.
* **Class attributes** are defined in the class body and are shared by all objects.

A mutable class attribute can cause an unexpected result, because every object shares it:

```python
class Notebook:
    pages = []  # Shared by all notebooks

first = Notebook()
second = Notebook()
first.pages.append("Page 1")

print(second.pages)  # Output: ['Page 1']
```

Creating the list with `self.pages = []` inside `__init__` avoids this problem.

---

# Types of Methods

| Type | First Parameter | Purpose |
| ---- | --------------- | ------- |
| Instance method | `self` | Works with one object |
| Class method (`@classmethod`) | `cls` | Works with the class, often to create objects in another way |
| Static method (`@staticmethod`) | None | A related helper that needs neither the object nor the class |

---

# Special Methods

Special methods have double underscores on both sides. Python calls them when an object is used with built-in functions or operators.

| Method | Used By | Purpose |
| ------ | ------- | ------- |
| `__str__` | `print()`, `str()` | Readable text for users |
| `__repr__` | Interactive mode, lists | Detailed text for developers |
| `__eq__` | `==` | Compares content |
| `__len__` | `len()` | Returns the number of items |
| `__iter__` | `for` loops | Makes an object iterable |

Without `__eq__`, two objects are equal only if they are the same object. A class that defines `__eq__` without `__hash__` creates objects that cannot be stored in a set or used as dictionary keys.

---

# Hands-On Practice Script

Location: `src/week-4/classes_practice.py`

```python
# classes_practice.py
"""Practice classes, objects, attributes, and methods."""


class StudySession:
    """A single study session on one topic."""

    # Class attribute: shared by all objects
    minutes_per_hour = 60

    def __init__(self, topic, minutes):
        # Instance attributes: separate for each object
        self.topic = topic
        self.minutes = minutes

    def extend(self, extra_minutes):
        """Add more time to the session."""
        self.minutes += extra_minutes

    def hours(self):
        """Return the length of the session in hours."""
        return self.minutes / self.minutes_per_hour

    @classmethod
    def from_text(cls, text):
        """Create a session from text such as 'Classes, 90'."""
        topic, minutes = text.split(",")
        return cls(topic.strip(), int(minutes))

    @staticmethod
    def is_valid_length(minutes):
        """Return True if the length fits into one day."""
        return 0 < minutes <= 24 * 60

    def __str__(self):
        return f"{self.topic} ({self.minutes} min)"

    def __repr__(self):
        return f"StudySession({self.topic!r}, {self.minutes!r})"

    def __eq__(self, other):
        if not isinstance(other, StudySession):
            return NotImplemented
        return (self.topic, self.minutes) == (other.topic, other.minutes)


def main():
    """Run the practice examples."""
    first = StudySession("Classes", 60)
    second = StudySession.from_text("Inheritance, 90")

    first.extend(30)
    print(first)
    print(f"Length in hours: {first.hours()}")
    print([first, second])

    print(f"Same content: {first == StudySession('Classes', 90)}")
    print(f"Same object: {first is StudySession('Classes', 90)}")
    print(f"Is 2000 minutes valid? {StudySession.is_valid_length(2000)}")


if __name__ == "__main__":
    main()
```

Execution of the script from the repository root:

```bash
python src/week-4/classes_practice.py
```

Output:

```text
Classes (90 min)
Length in hours: 1.5
[StudySession('Classes', 90), StudySession('Inheritance', 90)]
Same content: True
Same object: False
Is 2000 minutes valid? False
```

The last lines show the difference between `==` and `is`. The two sessions have the same content, but they are separate objects in memory.

---

# Learning Outcomes

This activity covered the following skills:

* Explaining the difference between a class and an object.
* Initializing objects with `__init__` and `self`.
* Distinguishing instance attributes from class attributes.
* Choosing between instance, class, and static methods.
* Using special methods to integrate objects with Python's built-in features.

---

# Conclusion

Classes keep related data and behavior in one place, which makes larger programs easier to organize. The next report builds on this foundation with the four core principles of OOP.

---

# References

* [Python Tutorial: Classes](https://docs.python.org/3/tutorial/classes.html)
* [Python Data Model: Special Method Names](https://docs.python.org/3/reference/datamodel.html#special-method-names)
* [PEP 8: Naming Conventions](https://peps.python.org/pep-0008/#naming-conventions)
