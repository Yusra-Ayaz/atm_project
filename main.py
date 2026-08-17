"""ATM System — console entry point.
Run: python main.py
"""

from atm_exceptions import ATMException, CardBlockedError, InvalidPINError
from bank import Bank
from atm import ATM


def money(x):
    return f"Rs. {x:,.2f}"


def choose_account(customer):
    if len(customer.accounts) == 1:
        return customer.accounts[0]
    print("\nSelect an account:")
    for i, acc in enumerate(customer.accounts, 1):
        print(f"  {i}. {acc.account_number} ({type(acc).__name__}) — Balance: {money(acc.balance)}")
    while True:
        choice = input("Enter choice: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(customer.accounts):
            return customer.accounts[int(choice) - 1]
        print("Invalid choice, try again.")


def run_session(atm, account):
    menu = """
====== ATM ======
1. Check Balance
2. Deposit
3. Withdraw
4. Transfer Money
5. Change PIN
6. Mini Statement
7. Exit
"""
    while True:
        print(menu)
        choice = input("Choose an option: ").strip()
        try:
            if choice == "1":
                print(f"Current Balance: {money(account.check_balance())}")

            elif choice == "2":
                amount = float(input("Enter deposit amount: "))
                txn = atm.deposit(account, amount)
                print(f"\nDeposit\n--------------------------------")
                print(f"Amount: {money(amount)}")
                print(f"Transaction ID: {txn.transaction_id}")
                print(f"New Balance: {money(account.balance)}")

            elif choice == "3":
                amount = float(input("Enter withdrawal amount: "))
                txn, combo = atm.withdraw(account, amount)
                notes = ", ".join(f"{c} x Rs.{d}" for d, c in sorted(combo.items(), reverse=True))
                print(f"\nWithdrawal successful. Dispensing: {notes}")
                print(f"Transaction ID: {txn.transaction_id}")
                print(f"New Balance: {money(account.balance)}")

            elif choice == "4":
                receiver_no = input("Enter receiver account number: ").strip()
                amount = float(input("Enter transfer amount: "))
                debit_txn, credit_txn = atm.transfer(account, receiver_no, amount)
                print(f"\nTransfer successful. Transaction ID: {debit_txn.transaction_id}")
                print(f"{account.account_number} -> {money(account.balance)}")

            elif choice == "5":
                old_pin = input("Enter current PIN: ").strip()
                new_pin = input("Enter new 4-digit PIN: ").strip()
                atm.change_pin(account, old_pin, new_pin)
                print("PIN changed successfully.")

            elif choice == "6":
                print("\n========== MINI STATEMENT ==========")
                print(f"Account: {account.account_number}")
                print(f"{'Date':<8}{'Type':<12}{'Amount':>12}")
                print("-" * 36)
                for txn in atm.mini_statement(account):
                    sign = "+" if txn.signed_amount() >= 0 else "-"
                    print(f"{txn.timestamp.strftime('%d-%b'):<8}{txn.label():<12}{sign}{abs(txn.signed_amount()):>10,.0f}")
                print(f"Current Balance: {money(account.balance)}")

            elif choice == "7":
                print("Thank you for using the ATM. Goodbye!")
                break

            else:
                print("Invalid option, please choose 1-7.")

        except ATMException as e:
            print(f"\n[ERROR] {e}")


def atm_login_flow(atm):
    card_number = input("Insert Card (enter card number): ").strip()
    card = None
    for cust in atm.bank.customers.values():
        for c in cust.cards:
            if c.card_number == card_number:
                card = c
    if card is None:
        print("Card not recognised.")
        return

    for attempt in range(3):
        pin = input("Enter PIN: ").strip()
        try:
            atm.authenticate(card, pin)
            break
        except CardBlockedError as e:
            print(f"[ERROR] {e}")
            return
        except InvalidPINError as e:
            print(f"[ERROR] {e}")
    else:
        return

    account = choose_account(card.customer)
    run_session(atm, account)


def build_demo_bank():
    bank = Bank("Demo National Bank")
    alice = bank.register_customer("Alice Khan", "alice@example.com")
    savings = bank.open_account(alice, "savings", pin="1234", opening_balance=100000)
    current = bank.open_account(alice, "current", pin="1234", opening_balance=20000)
    card = alice.issue_card(pin="1234")
    card.link_account(savings)
    card.link_account(current)

    bob = bank.register_customer("Bob Ali", "bob@example.com")
    bob_savings = bank.open_account(bob, "savings", pin="4321", opening_balance=50000)
    bob_card = bob.issue_card(pin="4321")
    bob_card.link_account(bob_savings)

    return bank, card, bob_card


if __name__ == "__main__":
    demo_bank, alice_card, bob_card = build_demo_bank()
    atm = ATM(demo_bank, cash_inventory={500: 10, 1000: 20, 5000: 10})

    print("=" * 50)
    print(" Welcome to the Demo ATM")
    print("=" * 50)
    print(f"Demo card (Alice, has Savings + Current): {alice_card.card_number} | PIN: 1234")
    print(f"Demo card (Bob, has Savings only):         {bob_card.card_number} | PIN: 4321")
    print(f"ATM cash available: {money(atm.total_cash())}")

    while True:
        atm_login_flow(atm)
        again = input("\nAnother customer? (y/n): ").strip().lower()
        if again != "y":
            print("Session ended.")
            break
