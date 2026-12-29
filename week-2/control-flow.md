# Control Flow Report

## AI-Assisted Software Development Internship

**Week 2 – Python Programming Fundamentals: Control Flow**

---

# Objective

The objective of this activity was to understand and apply control flow mechanisms in Python. Programs generally execute sequentially from top to bottom. Control flow allows developers to alter this default path by making decisions based on conditions or by repeating specific blocks of code multiple times. 

This report covers conditional structures (`if-elif-else`), loops (`for` and `while`), loop control mechanisms (`break`, `continue`, `pass`), and methods for preventing and stopping infinite execution.

---

# Conditional Statements

Conditional statements allow a program to execute different branches of code based on logical tests.

## Syntax and Indentation
Python uses indentation (normally 4 spaces) instead of curly brackets `{}` to define code blocks. A colon (`:`) marks the start of a code block.

```python
x = 15

if x > 10:
    print("x is greater than 10")  # Indented block
else:
    print("x is 10 or less")
```

## Multi-Way Branching with `elif`
When checking multiple mutually exclusive conditions, `elif` (short for else if) is used between `if` and `else`:
```python
score = 85

if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
elif score >= 70:
    grade = "C"
else:
    grade = "F"

print(f"Grade: {grade}")  # Output: Grade: B
```

## Nesting Conditionals
Conditionals can be nested inside other conditionals, though excessive nesting should be avoided as it reduces readability. Logical operators (`and`, `or`, `not`) can often simplify nested conditions:
```python
# Nested representation
if age >= 18:
    if has_license:
        print("You can drive.")

# Flat representation using logical operators (Recommended)
if age >= 18 and has_license:
    print("You can drive.")
```

---

# Loop Structures

Loops are used to execute a block of code repeatedly. Python supports two main types of loops: `for` and `while`.

## 1. The `for` Loop
A `for` loop is used to iterate over a sequence (such as a list, string, or range of numbers). It is ideal when the number of iterations is known in advance.

### Using the `range()` function
`range()` generates a sequence of numbers:
* `range(stop)` - starts at 0 and stops before `stop`.
* `range(start, stop)` - starts at `start` and stops before `stop`.
* `range(start, stop, step)` - generates numbers increments by `step`.

Example:
```python
# Iterating from 1 to 5
for i in range(1, 6):
    print(f"Iteration: {i}")
```

## 2. The `while` Loop
A `while` loop executes as long as a specified condition remains `True`. It is ideal when the number of iterations depends on runtime events or input changes rather than a fixed range.

Example:
```python
count = 5
while count > 0:
    print(f"Countdown: {count}")
    count -= 1  # Decrementing state to avoid infinite loop
```

---

# Loop Control Statements

Loop control statements change execution from its normal sequence.

## 1. The `break` Statement
Terminates the loop immediately. Execution moves to the first statement outside the loop.
```python
# Stops printing once number 5 is hit
for i in range(1, 10):
    if i == 5:
        break
    print(i)
```

## 2. The `continue` Statement
Skips the rest of the current iteration and jumps back to the top of the loop for the next iteration.
```python
# Prints only odd numbers (skips even numbers)
for i in range(1, 6):
    if i % 2 == 0:
        continue
    print(i)  # Output: 1, 3, 5
```

## 3. The `pass` Statement
A null operation. It acts as a syntax placeholder when a code statement is required grammatically, but no action is desired.
```python
# Loop to be implemented later
for i in range(5):
    pass  # Avoids syntax error
```

---

# Infinite Loops

An infinite loop is a loop that never terminates because its condition is always `True`.

## Cause and Prevention
Infinite loops typically happen when:
* The loop condition never updates to `False` (e.g., forgetting to decrement a counter).
* The logical condition is hardcoded to `True` without an exit `break`.

```python
# Infinite loop example (Do NOT run without a break)
while True:
    print("This will run forever unless terminated.")
    break  # Break saves from infinite loop
```

## How to Stop an Infinite Loop in the Terminal
If a script gets stuck in an infinite loop, it can be force-closed using:
* `Ctrl + C` (in both Windows PowerShell and Linux/macOS terminals).

This sends a `KeyboardInterrupt` signal to the Python interpreter, stopping execution immediately.

---

# Hands-On Practice Script

A script was written to demonstrate a simple menu selector and number analysis:

```python
# control_flow_practice.py
"""Menu program with conditions and loops."""

while True:
    print("\n=== Control Flow Menu ===")
    print("1. Display numbers from 1 to 5 (For Loop)")
    print("2. Find prime numbers up to 10 (Nested Loops)")
    print("3. Input validation loop (While Loop)")
    print("4. Exit")

    choice = input("Enter choice (1-4): ")

    if choice == "1":
        print("\nDisplaying 1 to 5:")
        for num in range(1, 6):
            print(num)

    elif choice == "2":
        print("\nPrime numbers up to 10:")
        for num in range(2, 11):
            is_prime = True
            for i in range(2, num):
                if num % i == 0:
                    is_prime = False
                    break
            if is_prime:
                print(f"{num} is prime")

    elif choice == "3":
        # Loop continues until user inputs an integer between 1 and 100
        while True:
            val_str = input("Enter a number between 1 and 100: ")
            if val_str.isdigit():
                val = int(val_str)
                if 1 <= val <= 100:
                    print(f"Valid number entered: {val}")
                    break
            print("Invalid input. Try again.")

    elif choice == "4":
        print("Exiting practice program. Goodbye!")
        break

    else:
        print("Invalid choice. Please select 1-4.")
```

Execution of the practice program:
```bash
python control_flow_practice.py
```

---

# Learning Outcomes

Upon completing this activity, the following competencies were achieved:
* Writing single and multi-branch decision structures using `if`, `elif`, and `else`.
* Structuring code syntax properly using indentation levels.
* Simplifying nested conditionals using logical operators.
* Determining when to use a definite `for` loop versus an indefinite `while` loop.
* Generating customized integer sequences using `range()`.
* Altering default loop behavior using `break`, `continue`, and `pass`.
* Identifying the causes of infinite loops and terminating them using `Ctrl + C` keyboard interrupts.

---

# Conclusion

Control flow represents the decision-making capability of a program. Proper use of logical statements prevents complex nested branching, and correct updates of loop variables ensure efficient iteration without infinite execution risks. Understanding these concepts prepares developers to implement complex algorithms and write modular code using functions.
