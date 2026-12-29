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
