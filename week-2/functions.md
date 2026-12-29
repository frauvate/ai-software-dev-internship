# Functions Report

## AI-Assisted Software Development Internship

**Week 2 – Python Programming Fundamentals: Functions and Modules**

---

# Objective

The objective of this activity was to understand modular programming in Python using functions and library modules. Writing monolithic scripts quickly leads to code duplication, debugging difficulties, and poor maintainability. Functions allow developers to group code into reusable, logical, and independent blocks. 

This report covers function definition, argument options (positional, keyword, default, and arbitrary arguments like `*args` and `**kwargs`), local and global variable scopes, standard PEP 257 documentation docstrings, and importing standard library modules.

---

# Defining and Calling Functions

A function is a block of organized, reusable code used to perform a single, related action.

## Syntax
* Functions are defined using the `def` keyword.
* Followed by the function name, parentheses `()`, and a colon `:`.
* The code block inside the function is indented.
* The `return` statement exits a function, optionally passing back an expression or value to the caller. If no return statement is defined, the function returns `None` by default.

```python
# Function definition
def greet_user(username):
    return f"Hello, {username}!"

# Function call
message = greet_user("Esma")
print(message)  # Output: Hello, Esma!
```

---

# Parameters and Arguments

Python provides flexible ways to pass arguments into functions.

## 1. Positional Arguments
Arguments must be passed to the function in the exact order they are defined.
```python
def describe_pet(animal_type, pet_name):
    print(f"I have a {animal_type} named {pet_name}.")

describe_pet("cat", "Whiskers")  # Order matters
```

## 2. Keyword Arguments
Arguments are identified by the parameter name, allowing them to be passed in any order.
```python
describe_pet(pet_name="Whiskers", animal_type="cat")  # Order does not matter
```

## 3. Default Parameter Values
Parameters can have default values. If the function is called without that argument, the default value is used.
```python
# Default value for animal_type is set to "dog"
def describe_pet(pet_name, animal_type="dog"):
    print(f"I have a {animal_type} named {pet_name}.")

describe_pet("Buddy")          # Output: I have a dog named Buddy.
describe_pet("Cleo", "rabbit") # Output: I have a rabbit named Cleo.
```
*Note: Parameters with default values must be placed after parameters without default values.*

## 4. Arbitrary Arguments (`*args` and `**kwargs`)
* **`*args`**: Collects extra positional arguments into a **tuple**.
* **`**kwargs`**: Collects extra keyword arguments into a **dictionary**.

```python
# Using *args to sum any quantity of numbers
def sum_all(*args):
    return sum(args)

print(sum_all(1, 2, 3, 4))  # Output: 10

# Using **kwargs to accept arbitrary key-value info
def print_profile(**kwargs):
    for key, value in kwargs.items():
        print(f"{key}: {value}")

print_profile(name="Esma", role="Intern", language="Python")
```

---

# Variable Scope and Lifetime

Scope refers to the region of a program where a variable is visible and accessible.

## Local Scope
Variables created inside a function belong to the local scope of that function and can only be used inside it. Their lifetime ends when the function returns.

## Global Scope
Variables created in the main body of the script belong to the global scope. They are accessible throughout the entire file.

```python
global_val = "Global"

def test_scope():
    local_val = "Local"
    print(local_val)   # Accessible
    print(global_val)  # Accessible

test_scope()
# print(local_val)     # NameError: name 'local_val' is not defined
```

## The `global` Keyword
To modify a global variable inside a local scope, the `global` keyword must be used. Modifying globals inside functions is generally discouraged in clean coding because it makes tracing state changes difficult.

```python
count = 0

def increment():
    global count
    count += 1

increment()
print(count)  # Output: 1
```

---

# Function Documentation (Docstrings)

A docstring (documenting string) is a string literal that occurs as the first statement in a function definition. It is used to explain what the function does, its parameters, and its return values.

PEP 257 outlines docstring conventions. Docstrings use triple double quotes `"""`.

Example:
```python
def calculate_area(width, height):
    """
    Calculate the area of a rectangle.

    Parameters:
    width (float): The width of the rectangle.
    height (float): The height of the rectangle.

    Returns:
    float: The calculated area of the rectangle.
    """
    return width * height
```

Docstrings can be accessed during runtime using the `__doc__` attribute or the `help()` function:
```python
print(calculate_area.__doc__)
```

---

# Using Standard Library Modules

Modules are files containing Python definitions and statements. Python comes with a rich set of built-in modules in its standard library.

## Import Syntax
```python
import math               # Standard import
from random import choice # Import specific function
import datetime as dt     # Import with alias name
```

## Common Built-in Modules

### 1. The `math` Module
Provides mathematical functions and constants:
```python
import math

print(math.sqrt(16))  # Output: 4.0
print(math.pi)        # Output: 3.141592653589793
```

### 2. The `random` Module
Used to generate pseudo-random numbers and selections:
```python
import random

print(random.randint(1, 10))       # Random integer between 1 and 10
items = ["apple", "banana", "cherry"]
print(random.choice(items))        # Selects a random element from list
```

### 3. The `datetime` Module
Provides classes for manipulating dates and times:
```python
import datetime

now = datetime.datetime.now()
print(now)                  # Output: current timestamp
print(now.strftime("%Y-%m-%d"))  # Output: e.g., 2026-08-06
```

---

# Hands-On Practice Script

A script was written to demonstrate custom functions with docstrings, default arguments, random selections, math utilities, and date calculations:

```python
# functions_practice.py
"""Custom functions that use standard library modules."""

import datetime
import math
import random


def generate_random_id(prefix="USER", digits=4):
    """
    Generates a unique identifier combining a prefix and random digits.

    Parameters:
    prefix (str): Prefix string before the numbers. Default is "USER".
    digits (int): Number of random digits to append. Default is 4.

    Returns:
    str: The generated random identifier.
    """
    number_part = ""
    for _ in range(digits):
        number_part += str(random.randint(0, 9))
    return f"{prefix}-{number_part}"


def calculate_circle_properties(radius):
    """
    Calculates the area and circumference of a circle.

    Parameters:
    radius (float): The radius of the circle.

    Returns:
    tuple: (area, circumference) formatted to 2 decimal places.
    """
    area = math.pi * (radius ** 2)
    circumference = 2 * math.pi * radius
    return round(area, 2), round(circumference, 2)


def calculate_deadline(start, days=7):
    """
    Calculates the deadline of a task.

    Parameters:
    start (datetime.date): The first day of the task.
    days (int): Number of days until the deadline. Default is 7.

    Returns:
    str: The deadline in the format YYYY-MM-DD.
    """
    deadline = start + datetime.timedelta(days=days)
    return deadline.strftime("%Y-%m-%d")


# --- Calling the custom functions ---

# 1. Generating random IDs with default and custom arguments
id_1 = generate_random_id()
id_2 = generate_random_id(prefix="EMP", digits=6)

print(f"Generated ID 1: {id_1}")
print(f"Generated ID 2: {id_2}")

# 2. Calculating properties using math functions
r = 5.0
c_area, c_circ = calculate_circle_properties(r)
print(f"\nCircle with radius {r}:")
print(f"Area: {c_area}")
print(f"Circumference: {c_circ}")

# 3. Calculating a deadline with the datetime module
today = datetime.date.today()
print(f"\nDeadline in 7 days: {calculate_deadline(today)}")
print(f"Deadline in 14 days: {calculate_deadline(today, days=14)}")
```

Execution of the practice program:
```bash
python functions_practice.py
```

---

# Learning Outcomes

Upon completing this activity, the following competencies were achieved:
* Writing modular, maintainable, and reusable Python scripts using functions.
* Differentiating between positional, keyword, and default parameters.
* Handling variable-length parameter sets using `*args` and `**kwargs`.
* Demonstrating local versus global scope control and managing namespaces.
* Documenting function behaviors using PEP 257 docstring conventions.
* Importing and leveraging Python standard library modules (`math`, `random`, `datetime`).

---

# Conclusion

Functions and library modules are the building blocks of clean code design. Dividing programs into single-responsibility functions makes code testable and readable. Utilizing built-in modules also prevents reinventing existing algorithms, boosting development speed. These modular capabilities are fundamental before implementing composite data structures (such as lists and dictionaries) and object-oriented architectures.
