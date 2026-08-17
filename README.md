# ATM System — Class-Based OOP Assignment

A console-based ATM System built with Python, demonstrating encapsulation,
inheritance, abstraction, and polymorphism.

## How to run

```bash
python3 main.py
```

Demo login details are printed when the program starts (a card number + PIN
for two demo customers). Follow the on-screen menu to check balance, deposit,
withdraw, transfer, change PIN, or view a mini statement.

## File structure

| File                 | Purpose                                             |
|----------------------|------------------------------------------------------|
| `atm_exceptions.py`  | Custom exception classes                            |
| `transaction.py`     | `Transaction` (abstract) + Deposit/Withdrawal/Transfer |
| `account.py`         | `Account` (abstract) + `SavingsAccount`/`CurrentAccount` |
| `card.py`            | ATM card + PIN attempt/blocking logic                |
| `customer.py`        | Customer class                                       |
| `bank.py`            | Bank: registers customers, opens accounts, transfers  |
| `atm.py`             | ATM: cash inventory, denomination dispensing, ops     |
| `main.py`            | Console menu, login flow, demo data                   |

## Requirements

Python 3.8+ (uses `abc`, no external packages needed).
