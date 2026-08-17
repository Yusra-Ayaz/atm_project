"""Bank class: registers customers, opens accounts, mediates transfers."""

from atm_exceptions import InvalidAccountError, InvalidAmountError, DailyLimitExceededError
from account import Account, SavingsAccount, CurrentAccount
from customer import Customer


class Bank:
    def __init__(self, name):
        self.name = name
        self.customers = {}
        self.accounts = {}

    def register_customer(self, name, contact):
        customer = Customer(name, contact)
        self.customers[customer.customer_id] = customer
        return customer

    def open_account(self, customer, account_type, pin, opening_balance=0):
        account_type = account_type.lower()
        if account_type == "savings":
            account = SavingsAccount(customer, pin, opening_balance)
        elif account_type == "current":
            account = CurrentAccount(customer, pin, opening_balance)
        else:
            raise InvalidAccountError("account_type must be 'savings' or 'current'.")
        customer.add_account(account)
        self.accounts[account.account_number] = account
        return account

    def find_account(self, account_number):
        account = self.accounts.get(account_number)
        if account is None:
            raise InvalidAccountError(f"Account {account_number} does not exist.")
        return account

    def transfer(self, sender, receiver_account_number, amount, apply_fee=True):
        if amount is None or amount <= 0:
            raise InvalidAmountError("Transfer amount must be positive.")

        receiver = self.find_account(receiver_account_number)
        if sender.account_number == receiver.account_number:
            raise InvalidAccountError("Sender and receiver cannot be the same account.")

        sender._ensure_active()
        receiver._ensure_active()

        sender._reset_daily_limits_if_new_day()
        if sender._daily_transferred + amount > sender.DAILY_WITHDRAWAL_LIMIT:
            raise DailyLimitExceededError("Daily transfer limit exceeded.")

        fee = Account.TRANSFER_FEE if apply_fee else 0
        total_debit = amount + fee

        sender._validate_post_withdrawal_balance(total_debit)

        sender._Account__balance -= total_debit
        receiver._Account__balance += amount
        sender._daily_transferred += amount

        debit_txn = sender._record_transfer(amount, receiver, "DEBIT")
        credit_txn = receiver._record_transfer(amount, sender, "CREDIT")
        return debit_txn, credit_txn
