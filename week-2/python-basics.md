# Python Basics Report

## AI-Assisted Software Development Internship

**Week 2 – Python Programming Fundamentals: Basics**

---

# Objective

The objective of this activity was to establish a solid understanding of the foundational components of the Python programming language. As a highly versatile and popular language in modern software development and AI engineering, mastering Python's basic syntax, variable behaviors, core data types, and operators is critical. 

This report documents the learning process and hands-on practices involving data representation, arithmetic operations, type casting, and standard PEP 8 naming conventions.

---

# Introduction to Python

Python is a high-level, interpreted, and dynamically typed programming language known for its clear syntax and readability. Key architectural features include:

* **Interpreted:** Python code is executed line-by-line by the Python interpreter, which translates human-readable source code into intermediate bytecode and then into machine instructions. This eliminates the compile-before-run step, accelerating the development feedback loop.
* **Dynamically Typed:** Unlike statically typed languages (such as C++ or Java), Python does not require developers to declare the data type of a variable before using it. The type is bound to the value at runtime.
* **Readable Syntax:** Python emphasizes spacing and indentation instead of curly braces or semicolons, which reduces visual clutter and enforces cleaner styling.

---

# Variables and PEP 8 Naming Conventions

Variables in Python act as containers or references storing data values in memory. A variable is created the moment a value is assigned to it using the assignment operator (`=`).

## Variable Naming Rules
* Variable names must start with a letter or an underscore (`_`).
* They cannot start with a number.
* They can only contain alphanumeric characters and underscores (`A-z`, `0-9`, and `_`).
* Variable names are case-sensitive (`age`, `Age`, and `AGE` are three different variables).
* They cannot contain spaces or Python reserved keywords (e.g., `class`, `def`, `if`, `while`, `import`).

## PEP 8 Standard
PEP 8 is the official style guide for Python code. For variables, it recommends the **snake_case** convention:
* Lowercase letters only.
* Words separated by underscores.

Example:
```python
# Good PEP 8 naming
user_age = 23
total_price = 150.75
is_active = True

# Bad naming style
UserAge = 23      # CamelCase (reserved for classes)
totalprice = 150  # Hard to read without underscores
```

---

# Basic Data Types

Python has several built-in basic data types used to store different kinds of information:

| Data Type | Keyword | Description | Example |
| --------- | ------- | ----------- | ------- |
| Integer   | `int`   | Whole numbers, positive or negative, without decimals. | `score = 100` |
| Float     | `float` | Real numbers containing one or more decimals. | `pi = 3.14159` |
| String    | `str`   | Sequence of characters enclosed in single or double quotes. | `name = "Esma"` |
| Boolean   | `bool`  | Represents truth value, either `True` or `False`. | `is_valid = True` |

The data type of any variable can be checked dynamically during execution using the built-in `type()` function:
```python
x = 10
print(type(x))  # Output: <class 'int'>

y = "Hello"
print(type(y))  # Output: <class 'str'>
```

---

# Type Casting

Type casting is the process of converting a variable from one data type to another.

## Implicit Type Conversion
Python automatically converts one data type to another when it is safe to do so. For example, adding an integer and a float yields a float:
```python
num_int = 5
num_flt = 2.5
result = num_int + num_flt
print(result)       # Output: 7.5
print(type(result)) # Output: <class 'float'>
```

## Explicit Type Conversion
Developers convert types manually using built-in constructor functions:
* `int()` - converts a value to an integer (truncates floats, parses valid numeric strings).
* `float()` - converts a value to a floating-point number.
* `str()` - converts a value to a string representation.
* `bool()` - converts a value to a boolean (any non-zero/non-empty value becomes `True`, while `0`, `None`, and empty strings/structures become `False`).

Example:
```python
# String to Integer conversion
age_str = "25"
age_int = int(age_str)  # age_int becomes integer 25

# Float to Integer conversion
price = 99.99
price_int = int(price)  # price_int becomes 99 (decimal truncated)

# Integer to String conversion
count = 10
count_str = str(count)  # count_str becomes "10"
```

---

# Python Operators

Operators are special symbols used to perform operations on variables and values.

## 1. Arithmetic Operators
Used to perform standard mathematical calculations:

| Operator | Name | Example | Result (if x = 10, y = 3) |
| -------- | ---- | ------- | -------------------------- |
| `+`      | Addition | `x + y` | `13` |
| `-`      | Subtraction | `x - y` | `7` |
| `*`      | Multiplication | `x * y` | `30` |
| `/`      | Division | `x / y` | `3.3333333333333335` |
| `%`      | Modulus (Remainder) | `x % y` | `1` |
| `**`     | Exponentiation (Power) | `x ** y` | `1000` |
| `//`     | Floor Division (Integer Div) | `x // y` | `3` |

## 2. Assignment Operators
Used to assign values to variables, often combining arithmetic operations with assignment:

| Operator | Example | Equivalent To |
| -------- | ------- | ------------- |
| `=`      | `x = 5` | `x = 5` |
| `+=`     | `x += 3`| `x = x + 3` |
| `-=`     | `x -= 2`| `x = x - 2` |
| `*=`     | `x *= 4`| `x = x * 4` |
| `/=`     | `x /= 2`| `x = x / 2` |

## 3. Comparison Operators
Used to compare two values, returning a boolean (`True` or `False`):

* `==` : Equal to
* `!=` : Not equal to
* `>`  : Greater than
* `<`  : Less than
* `>=` : Greater than or equal to
* `<=` : Less than or equal to

## 4. Logical Operators
Used to combine conditional statements:

* `and` : Returns `True` if both statements are true.
* `or`  : Returns `True` if at least one of the statements is true.
* `not` : Reverses the logical state (returns `True` if the operand is false).

Example:
```python
a = 10
b = 20
print(a > 5 and b < 30)  # Output: True
print(not (a == b))      # Output: True
```

---

# Hands-On Practice Script

A simple script was implemented to practice input collection, type casting, mathematical calculations, and formatted output printing using f-strings:

```python
# input_practice.py
"""User profile with input, type casting, and operators."""

# 1. Collect user inputs (input() always returns a string)
name = input("Enter your name: ")
birth_year_str = input("Enter your birth year: ")
height_str = input("Enter your height in meters (e.g., 1.75): ")

# 2. Type casting inputs to appropriate numeric types
birth_year = int(birth_year_str)
height = float(height_str)

# 3. Calculate current age based on birth year
current_year = 2026
age = current_year - birth_year

# 4. Perform calculations using arithmetic operators
height_squared = height ** 2

# 5. Output formatted details using f-strings
print("\n--- User Profile ---")
print(f"Name: {name} (Type: {type(name)})")
print(f"Age: {age} years old (Type: {type(age)})")
print(f"Height: {height} m (Type: {type(height)})")
print(f"Height Squared: {height_squared:.4f}")
```

Execution of the script in the terminal:
```bash
python input_practice.py
```

---

# Learning Outcomes

Upon completing this activity, the following competencies were achieved:
* Differentiating between interpreted and compiled programming execution models.
* Organizing code variables in compliance with official PEP 8 style guides.
* Declaring variables and checking data types dynamically with `type()`.
* Working with core primitive types: `int`, `float`, `str`, and `bool`.
* Performing explicit type conversions safely using constructor casting functions.
* Implementing calculations using arithmetic, assignment, comparison, and logical operators.
* Building interactive CLI scripts that collect user input and output formatted text.

---

# Conclusion

Understanding Python's basic syntax and data representation lays a crucial foundation for structural programming. Establishing good naming habits, understanding how variables behave dynamically in memory, and executing explicit casting prevent common bugs during calculations and data transfers. These core elements will be expanded in upcoming activities focusing on control flow structures and logical branch statements.
