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
