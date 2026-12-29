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
