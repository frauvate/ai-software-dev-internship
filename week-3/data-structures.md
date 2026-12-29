# Data Structures Report

## AI-Assisted Software Development Internship

**Week 3 – Advanced Python & Core Data Structures: Data Structures**

---

# Objective

The objective of this activity was to learn how Python stores and organizes groups of values. The basic types covered in Week 2 hold a single value, while most programs work with collections of related data.

This report covers lists, tuples, dictionaries, sets, and list comprehensions. It also explains how to choose a suitable structure for a given problem.

---

# Overview of Core Data Structures

| Structure | Syntax | Ordered | Mutable | Duplicates | Typical Use |
| --------- | ------ | ------- | ------- | ---------- | ----------- |
| List | `[1, 2, 3]` | Yes | Yes | Allowed | A sequence that changes over time |
| Tuple | `(1, 2, 3)` | Yes | No | Allowed | A fixed group of related values |
| Dictionary | `{"a": 1}` | Yes (insertion order) | Yes | Keys must be unique | Looking up values by key |
| Set | `{1, 2, 3}` | No | Yes | Not allowed | Unique values and membership tests |

A **mutable** object can be changed after it is created. An **immutable** object cannot.

---

# Lists

A list stores items in order. Items are accessed by index, starting from `0`, and negative indexes count from the end.

```python
tasks = ["read", "code", "test"]

print(tasks[0])    # Output: read
print(tasks[-1])   # Output: test
print(tasks[0:2])  # Output: ['read', 'code']
```

## Common List Methods

| Method | Description |
| ------ | ----------- |
| `append(x)` | Adds one item to the end |
| `extend(items)` | Adds every item from another iterable |
| `insert(i, x)` | Inserts an item before index `i` |
| `remove(x)` | Removes the first matching item |
| `pop(i)` | Removes and returns an item (the last one by default) |
| `sort()` | Sorts the list in place and returns `None` |

`sort()` changes the original list, while the built-in `sorted()` function returns a new one:

```python
numbers = [3, 1, 2]
ordered = sorted(numbers)

print(numbers)  # Output: [3, 1, 2]
print(ordered)  # Output: [1, 2, 3]
```

## References and Copies

Assigning a list to a second variable does not copy it. Both names refer to the same object:

```python
original = [1, 2]
alias = original
copy = original.copy()

original.append(3)

print(alias)  # Output: [1, 2, 3]
print(copy)   # Output: [1, 2]
```

`copy()` creates a shallow copy, so nested lists inside it are still shared with the original.

---

# List Comprehensions

A list comprehension builds a new list from an iterable in a single expression:

```python
# Loop version
squares = []
for n in range(1, 6):
    if n % 2 == 1:
        squares.append(n ** 2)

# Comprehension version
squares = [n ** 2 for n in range(1, 6) if n % 2 == 1]
print(squares)  # Output: [1, 9, 25]
```

Comprehensions suit short transformations and filters. A normal loop is easier to read when the logic has several steps.

---

# Tuples

A tuple is an ordered collection that cannot be modified. It is useful for values that belong together, such as a date or a coordinate.

```python
release_date = (2026, 7, 24)
year, month, day = release_date  # Unpacking

print(year)  # Output: 2026
# release_date[0] = 2027  # TypeError: tuples do not support item assignment
```

A tuple with one item needs a trailing comma: `(5,)` is a tuple, while `(5)` is just the integer `5`.

Tuples are compared item by item from left to right. A `(year, month, day)` tuple therefore sorts in chronological order.

---

# Dictionaries

A dictionary stores key-value pairs. Keys must be unique and hashable, so strings, numbers, and tuples of immutable values can be used as keys, but lists cannot.

```python
model = {"id": "claude-opus-5", "provider": "Anthropic"}

print(model["id"])                # Output: claude-opus-5
print(model.get("price", "n/a"))  # Output: n/a

model["active"] = True  # Adds a new key
for key, value in model.items():
    print(f"{key}: {value}")
```

Reading a missing key with square brackets raises a `KeyError`. The `get()` method returns a default value instead.

---

# Sets

A set stores unique values and supports mathematical set operations.

```python
week_2 = {"functions", "loops"}
week_3 = {"functions", "files"}

print(week_2 & week_3)          # Intersection: {'functions'}
print(sorted(week_2 | week_3))  # Union: ['files', 'functions', 'loops']
print(week_3 - week_2)          # Difference: {'files'}
```

Sets do not keep a defined order, so `sorted()` is used when the output must be predictable. An empty set is created with `set()`, because `{}` creates an empty dictionary.

---

# Hands-On Practice Script

The script below combines all four structures in a small catalog of AI models. The catalog lists selected Claude and GPT models that were available at the end of July 2026.

Location: `src/week-3/data_structures_practice.py`

```python
# data_structures_practice.py
"""Practice core data structures with a small AI model catalog."""

# A list of dictionaries. Each release date is a tuple: (year, month, day).
MODELS = [
    {"id": "claude-fable-5", "provider": "Anthropic", "date": (2026, 6, 9)},
    {"id": "claude-sonnet-5", "provider": "Anthropic", "date": (2026, 6, 30)},
    {"id": "claude-opus-5", "provider": "Anthropic", "date": (2026, 7, 24)},
    {"id": "gpt-5.6-sol", "provider": "OpenAI", "date": (2026, 7, 9)},
    {"id": "gpt-5.6-terra", "provider": "OpenAI", "date": (2026, 7, 9)},
    {"id": "gpt-5.6-luna", "provider": "OpenAI", "date": (2026, 7, 9)},
]


def group_by_provider(models):
    """Return a dictionary that maps each provider to a list of model IDs."""
    groups = {}
    for model in models:
        groups.setdefault(model["provider"], []).append(model["id"])
    return groups


def released_in(models, year, month):
    """Return the IDs of the models released in the given month."""
    return [
        model["id"]
        for model in models
        if model["date"][:2] == (year, month)
    ]


def find_newest(models):
    """Return the model with the latest release date."""
    return max(models, key=lambda model: model["date"])


def main():
    """Run the practice examples."""
    print("--- Models by provider ---")
    for provider, model_ids in group_by_provider(MODELS).items():
        print(f"{provider}: {', '.join(model_ids)}")

    print("\n--- Released in July 2026 ---")
    print(released_in(MODELS, 2026, 7))

    print("\n--- Newest model ---")
    newest = find_newest(MODELS)
    year, month, day = newest["date"]  # Tuple unpacking
    print(f"{newest['id']} ({year}-{month:02d}-{day:02d})")

    print("\n--- Set operations on weekly topics ---")
    week_2 = {"functions", "loops", "modules"}
    week_3 = {"functions", "files", "exceptions"}
    print(f"Both weeks: {sorted(week_2 & week_3)}")
    print(f"New in week 3: {sorted(week_3 - week_2)}")
    print(f"All topics: {sorted(week_2 | week_3)}")


if __name__ == "__main__":
    main()
```

Execution of the script from the repository root:

```bash
python src/week-3/data_structures_practice.py
```

Output:

```text
--- Models by provider ---
Anthropic: claude-fable-5, claude-sonnet-5, claude-opus-5
OpenAI: gpt-5.6-sol, gpt-5.6-terra, gpt-5.6-luna

--- Released in July 2026 ---
['claude-opus-5', 'gpt-5.6-sol', 'gpt-5.6-terra', 'gpt-5.6-luna']

--- Newest model ---
claude-opus-5 (2026-07-24)

--- Set operations on weekly topics ---
Both weeks: ['functions']
New in week 3: ['exceptions', 'files']
All topics: ['exceptions', 'files', 'functions', 'loops', 'modules']
```

## How the Structures Were Chosen

* The catalog is a **list** because it is a sequence of similar records.
* Each model is a **dictionary** because its fields are easier to understand by name than by position.
* Each date is a **tuple** because its three parts do not change, and tuples sort chronologically.
* The weekly topics are **sets** because the goal is to compare unique values.

In `group_by_provider()`, `setdefault()` returns the existing list for a provider, or stores and returns a new empty list if the provider has not been seen yet.

---

# Learning Outcomes

This activity covered the following skills:

* Choosing between lists, tuples, dictionaries, and sets.
* Accessing, slicing, modifying, and sorting lists.
* Distinguishing a reference to a list from a copy of it.
* Writing list comprehensions with conditions.
* Unpacking and comparing tuples.
* Reading dictionary values safely with `get()`.
* Comparing collections using set operations.

---

# Conclusion

Each data structure makes certain operations simple, so choosing the right one reduces the amount of code needed. Combining them, as in a list of dictionaries, makes it possible to represent realistic data. The next report uses the same structures to process data read from files.

---

# References

* [Python Tutorial: Data Structures](https://docs.python.org/3/tutorial/datastructures.html)
* [Claude model deprecations and model IDs](https://platform.claude.com/docs/en/about-claude/model-deprecations)
* [Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview)
* [OpenAI API changelog](https://developers.openai.com/api/docs/changelog)
