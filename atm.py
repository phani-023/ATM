# ============================================================
#   BANKING ATM SIMULATOR
#   Python Project for TCS Fresher Interview
#   Concepts: OOP, File Handling (JSON), Exception Handling,
#             Loops, Functions, Datetime
# ============================================================

import json          # To save/load data in JSON format
import os            # To check if file exists
import random        # To generate account numbers
from datetime import datetime  # To record transaction date & time


# ============================================================
# CLASS 1: Account
# Represents ONE bank account with all its data and actions
# ============================================================

class Account:

    # __init__ is the constructor — runs when we create a new account
    def __init__(self, account_number, holder_name, pin, balance=0):
        self.account_number = account_number   # Unique 10-digit number
        self.holder_name    = holder_name      # Name of the account holder
        self.pin            = pin              # 4-digit PIN (stored as string)
        self.balance        = balance          # Current balance (starts at 0)
        self.transactions   = []               # List to store all transactions

    # ----- DEPOSIT -----
    def deposit(self, amount):
        if amount <= 0:
            return False, "Amount must be greater than zero."
        self.balance += amount
        self.transactions.append({
            "type"    : "Deposit",
            "amount"  : amount,
            "balance" : self.balance,
            "date"    : datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        })
        return True, f"Rs.{amount:.2f} deposited successfully."

    # ----- WITHDRAW -----
    def withdraw(self, amount):
        if amount <= 0:
            return False, "Amount must be greater than zero."
        if amount > self.balance:
            return False, "Insufficient balance!"
        self.balance -= amount
        self.transactions.append({
            "type"    : "Withdrawal",
            "amount"  : amount,
            "balance" : self.balance,
            "date"    : datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        })
        return True, f"Rs.{amount:.2f} withdrawn successfully."

    # ----- GET TRANSACTION HISTORY -----
    def get_history(self):
        return self.transactions

    # ----- CONVERT ACCOUNT TO DICTIONARY (for saving to JSON) -----
    def to_dict(self):
        return {
            "account_number" : self.account_number,
            "holder_name"    : self.holder_name,
            "pin"            : self.pin,
            "balance"        : self.balance,
            "transactions"   : self.transactions
        }

    # ----- CREATE ACCOUNT OBJECT FROM DICTIONARY (for loading from JSON) -----
    # @classmethod means this belongs to the CLASS, not an object
    @classmethod
    def from_dict(cls, data):
        acc = cls(
            data["account_number"],
            data["holder_name"],
            data["pin"],
            data["balance"]
        )
        acc.transactions = data["transactions"]
        return acc


# ============================================================
# CLASS 2: ATM
# Manages all accounts and provides the ATM operations
# ============================================================

class ATM:

    FILE_NAME = "bank_data.json"   # Class variable: filename for storing data

    def __init__(self):
        self.accounts        = {}    # Dictionary: {account_number: Account object}
        self.current_account = None  # Tracks who is currently logged in
        self.load_data()             # Load existing accounts from file at startup

    # ----------------------------------------------------------------
    # FILE OPERATIONS — Save and Load account data using JSON
    # ----------------------------------------------------------------

    def save_data(self):
        """Save all accounts to JSON file."""
        data = {}
        for acc_num, acc in self.accounts.items():
            data[acc_num] = acc.to_dict()
        with open(self.FILE_NAME, "w") as f:
            json.dump(data, f, indent=4)

    def load_data(self):
        """Load accounts from JSON file if it exists."""
        if os.path.exists(self.FILE_NAME):
            with open(self.FILE_NAME, "r") as f:
                data = json.load(f)
            for acc_num, acc_data in data.items():
                self.accounts[acc_num] = Account.from_dict(acc_data)

    # ----------------------------------------------------------------
    # ACCOUNT CREATION
    # ----------------------------------------------------------------

    def create_account(self):
        print("\n" + "=" * 45)
        print("           CREATE NEW ACCOUNT")
        print("=" * 45)

        # Get and validate name
        name = input("  Enter your full name : ").strip()
        if not name:
            print("  [ERROR] Name cannot be empty.")
            return

        # Generate a unique 10-digit account number
        acc_num = str(random.randint(1000000000, 9999999999))
        while acc_num in self.accounts:          # Make sure it's unique
            acc_num = str(random.randint(1000000000, 9999999999))

        # Get and validate 4-digit PIN
        pin = input("  Set a 4-digit PIN     : ").strip()
        if not pin.isdigit() or len(pin) != 4:
            print("  [ERROR] PIN must be exactly 4 digits.")
            return

        confirm_pin = input("  Confirm your PIN      : ").strip()
        if pin != confirm_pin:
            print("  [ERROR] PINs do not match. Please try again.")
            return

        # Get initial deposit (optional)
        try:
            initial = float(input("  Initial deposit (Rs.)  : "))
            if initial < 0:
                print("  [ERROR] Deposit cannot be negative.")
                return
        except ValueError:
            print("  [ERROR] Invalid amount entered.")
            return

        # Create Account object and store it
        account = Account(acc_num, name, pin, initial)

        # Record the initial deposit as first transaction
        if initial > 0:
            account.transactions.append({
                "type"    : "Initial Deposit",
                "amount"  : initial,
                "balance" : initial,
                "date"    : datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            })

        self.accounts[acc_num] = account
        self.save_data()   # Save to file immediately

        print("\n  [SUCCESS] Account created successfully!")
        print(f"  Account Number : {acc_num}")
        print(f"  Account Holder : {name}")
        print(f"  Opening Balance: Rs.{initial:.2f}")
        print("=" * 45)

    # ----------------------------------------------------------------
    # LOGIN WITH PIN AUTHENTICATION (max 3 attempts)
    # ----------------------------------------------------------------

    def login(self):
        print("\n" + "=" * 45)
        print("              ATM LOGIN")
        print("=" * 45)

        acc_num = input("  Enter Account Number : ").strip()

        # Check if account exists
        if acc_num not in self.accounts:
            print("  [ERROR] Account not found.")
            return False

        # Allow 3 attempts for PIN
        for attempt in range(1, 4):
            pin = input(f"  Enter PIN (Attempt {attempt}/3): ").strip()

            if pin == self.accounts[acc_num].pin:
                self.current_account = self.accounts[acc_num]
                print(f"\n  [SUCCESS] Welcome, {self.current_account.holder_name}!")
                return True
            else:
                remaining = 3 - attempt
                if remaining > 0:
                    print(f"  [ERROR] Wrong PIN. {remaining} attempt(s) remaining.")
                else:
                    print("  [LOCKED] Too many wrong attempts. Please try later.")

        return False

    # ----------------------------------------------------------------
    # LOGOUT
    # ----------------------------------------------------------------

    def logout(self):
        name = self.current_account.holder_name
        self.current_account = None
        print(f"\n  Goodbye, {name}! Thank you for banking with us.")

    # ----------------------------------------------------------------
    # DEPOSIT
    # ----------------------------------------------------------------

    def deposit(self):
        print("\n--- Deposit Money ---")
        try:
            amount = float(input("  Enter amount to deposit : Rs."))
            success, message = self.current_account.deposit(amount)
            if success:
                print(f"  [SUCCESS] {message}")
                print(f"  Updated Balance : Rs.{self.current_account.balance:.2f}")
                self.save_data()
            else:
                print(f"  [ERROR] {message}")
        except ValueError:
            print("  [ERROR] Please enter a valid number.")

    # ----------------------------------------------------------------
    # WITHDRAW
    # ----------------------------------------------------------------

    def withdraw(self):
        print("\n--- Withdraw Money ---")
        try:
            amount = float(input("  Enter amount to withdraw : Rs."))
            success, message = self.current_account.withdraw(amount)
            if success:
                print(f"  [SUCCESS] {message}")
                print(f"  Remaining Balance : Rs.{self.current_account.balance:.2f}")
                self.save_data()
            else:
                print(f"  [ERROR] {message}")
        except ValueError:
            print("  [ERROR] Please enter a valid number.")

    # ----------------------------------------------------------------
    # CHECK BALANCE
    # ----------------------------------------------------------------

    def check_balance(self):
        print("\n--- Account Balance ---")
        print(f"  Account Holder  : {self.current_account.holder_name}")
        print(f"  Account Number  : {self.current_account.account_number}")
        print(f"  Current Balance : Rs.{self.current_account.balance:.2f}")

    # ----------------------------------------------------------------
    # TRANSACTION HISTORY
    # ----------------------------------------------------------------

    def view_history(self):
        print("\n--- Transaction History ---")
        history = self.current_account.get_history()

        if not history:
            print("  No transactions found.")
            return

        # Print table header
        print(f"  {'Date':<22} {'Type':<20} {'Amount':>12} {'Balance':>12}")
        print("  " + "-" * 68)

        # Print each transaction
        for t in history:
            print(f"  {t['date']:<22} {t['type']:<20} Rs.{t['amount']:>8.2f} Rs.{t['balance']:>8.2f}")


# ============================================================
# MAIN FUNCTION — Entry point of the program
# ============================================================

def main():

    atm = ATM()   # Create one ATM object (loads existing data from file)

    print("\n" + "=" * 45)
    print("     WELCOME TO PYTHON ATM SIMULATOR")
    print("         Developed in Python 3")
    print("=" * 45)

    # Outer loop — stays until user exits
    while True:
        print("\n--- MAIN MENU ---")
        print("  1. Create New Account")
        print("  2. Login to Your Account")
        print("  3. Exit")
        print("-" * 25)

        choice = input("  Enter your choice (1/2/3): ").strip()

        if choice == "1":
            atm.create_account()

        elif choice == "2":
            if atm.login():   # Login returns True if successful
                # Inner loop — ATM operations after login
                while True:
                    print("\n--- ATM MENU ---")
                    print("  1. Check Balance")
                    print("  2. Deposit Money")
                    print("  3. Withdraw Money")
                    print("  4. Transaction History")
                    print("  5. Logout")
                    print("-" * 25)

                    op = input("  Enter your choice (1-5): ").strip()

                    if op == "1":
                        atm.check_balance()
                    elif op == "2":
                        atm.deposit()
                    elif op == "3":
                        atm.withdraw()
                    elif op == "4":
                        atm.view_history()
                    elif op == "5":
                        atm.logout()
                        break       # Go back to Main Menu
                    else:
                        print("  [ERROR] Invalid option. Please enter 1 to 5.")

        elif choice == "3":
            print("\n  Thank you for using Python ATM Simulator!")
            print("  Goodbye!\n")
            break   # Exit the program

        else:
            print("  [ERROR] Invalid choice. Please enter 1, 2, or 3.")


# ============================================================
# PROGRAM STARTS HERE
# This condition ensures main() runs only when this file is
# executed directly, not when imported as a module.
# ============================================================

if __name__ == "__main__":
    main()

