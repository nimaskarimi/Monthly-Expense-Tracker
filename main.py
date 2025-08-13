import csv
import os
import json
from datetime import datetime
import matplotlib.pyplot as plt

FILENAME = "expenses.csv"
CONFIG_FILE = "budgets.json"
FIELDNAMES = ["date", "category", "amount", "description"]

def initialize_files():
    if not os.path.isfile(FILENAME):
        with open(FILENAME, mode='w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()

    if not os.path.isfile(CONFIG_FILE):
        with open(CONFIG_FILE, 'w') as f:
            json.dump({}, f)

def add_expense():
    date = datetime.now().strftime("%Y-%m-%d")
    category = input("Enter category: ").strip().lower()
    
    while True:
        try:
            amount = float(input("Enter amount spent: ").strip())
            if amount < 0:
                print("Amount must be positive.")
                continue
            break
        except ValueError:
            print("Invalid number. Try again.")

    description = input("Optional description: ").strip()

    with open(FILENAME, mode='a', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writerow({
            "date": date,
            "category": category,
            "amount": f"{amount:.2f}",
            "description": description
        })

    print("Expense added successfully!")
    check_budget(category, amount)

def show_summary():
    expenses = {}
    total = 0.0
    today = datetime.now().strftime("%Y-%m")

    if not os.path.isfile(FILENAME):
        print("No expenses recorded yet.")
        return

    with open(FILENAME, mode='r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["date"].startswith(today):
                cat = row["category"].strip().lower()
                amt = float(row["amount"])
                expenses[cat] = expenses.get(cat, 0) + amt
                total += amt

    if not expenses:
        print("No expenses for this month.")
        return

    print(f"\nExpense Summary for {today}:")
    for cat, amt in expenses.items():
        print(f"  {cat.capitalize()}: ${amt:.2f}")
    print(f"Total: ${total:.2f}\n")

    plot_chart(expenses)

def set_budget():
    category = input("Enter category to set budget for: ").strip().lower()
    while True:
        try:
            budget = float(input(f"Enter monthly budget for '{category}': ").strip())
            break
        except ValueError:
            print("Invalid number. Try again.")

    budgets = load_budgets()
    budgets[category] = budget
    save_budgets(budgets)
    print(f"Budget for '{category}' set to ${budget:.2f}")

def check_budget(category, amount):
    budgets = load_budgets()
    if category in budgets:
        spent = get_category_spent(category)
        if spent > budgets[category]:
            print(f"WARNING: You exceeded your budget for '{category}' (${budgets[category]:.2f})")
        elif spent > budgets[category] * 0.9:
            print(f"ALERT: You are close to exceeding your budget for '{category}'")

def get_category_spent(category):
    today = datetime.now().strftime("%Y-%m")
    spent = 0
    with open(FILENAME, mode='r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["date"].startswith(today) and row["category"].lower() == category:
                spent += float(row["amount"])
    return spent

def load_budgets():
    with open(CONFIG_FILE, 'r') as f:
        return json.load(f)

def save_budgets(budgets):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(budgets, f, indent=4)

def plot_chart(expenses):
    categories = list(expenses.keys())
    amounts = list(expenses.values())

    plt.figure(figsize=(6, 4))
    plt.bar(categories, amounts, color='skyblue')
    plt.title("Monthly Spending by Category")
    plt.xlabel("Category")
    plt.ylabel("Amount ($)")
    plt.tight_layout()
    plt.show()

def main():
    initialize_files()
    while True:
        print("\n--- Expense Tracker ---")
        print("1. Add an expense")
        print("2. Show monthly summary")
        print("3. Set category budget")
        print("4. Exit")
        choice = input("Choose an option: ").strip()
        
        if choice == '1':
            add_expense()
        elif choice == '2':
            show_summary()
        elif choice == '3':
            set_budget()
        elif choice == '4':
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()