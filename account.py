"""Account hierarchy: Account (abstract) -> SavingsAccount, CurrentAccount."""

from abc import ABC, abstractmethod
from datetime import date
import itertools

from atm_exceptions import (
    InvalidPINError,
    InvalidAmountError,
    AccountInactiveError,
    InsufficientBalanceError,
    DailyLimitExceededError,
)
from transaction import DepositTransaction, WithdrawalTransaction, TransferTransaction


class Account(ABC):
    """Abstract base account holding all shared behaviour."""

    WITHDRAWAL_FEE = 50
    TRANSFER_FEE = 100
    _acc_counter = itertools.count(10001)

    def __init__(self, holder, pin, opening_balance=0):
        self.account_number = str(next(Account._acc_counter))
        self.holder = holder
        self.__balance = opening_balance
        self.__pin = str(pin)
        self._status = "ACTIVE"
        self._transactions = []
        self._daily_withdrawn = 0.0
        self._daily_transferred = 0.0
        self._limit_date = date.today()

    @property
    def balance(self):
        return self.__balance

    @property
    def status(self):
        return self._status

    def _reset_daily_limits_if_new_day(self):
        if self._limit_date != date.today():
            self._daily_withdrawn = 0.0
            self._daily_transferred = 0.0
            self._limit_date = date.today()

    def _ensure_active(self):
        if self._status != "ACTIVE":
            raise AccountInactiveError(f"Account {self.account_number} is {self._status}.")

    def _ensure_positive(self, amount):
        if amount is None or amount <= 0:
            raise InvalidAmountError("Amount must be positive.")

    def verify_pin(self, pin):
        return self.__pin == str(pin)

    def change_pin(self, old_pin, new_pin):
        if not self.verify_pin(old_pin):
            raise InvalidPINError("Old PIN is incorrect.")
        if not (str(new_pin).isdigit() and len(str(new_pin)) == 4):
            raise InvalidPINError("New PIN must be exactly 4 digits.")
        self.__pin = str(new_pin)
        return True

    @abstractmethod
    def calculate_withdrawal_limit(self):
        """Max amount allowed per withdrawal transaction (polymorphic)."""
        raise NotImplementedError

    @abstractmethod
    def _validate_post_withdrawal_balance(self, amount):
        """Raise InsufficientBalanceError if this debit breaks the rule."""
        raise NotImplementedError

    def deposit(self, amount, record=True):
        self._ensure_active()
        self._ensure_positive(amount)
        self.__balance += amount
        if record:
            txn = DepositTransaction(self, amount)
            self._transactions.append(txn)
            return txn

    def withdraw(self, amount, record=True, apply_fee=True):
        self._ensure_active()
        self._ensure_positive(amount)
        self._reset_daily_limits_if_new_day()

        per_txn_limit = self.calculate_withdrawal_limit()
        if amount > per_txn_limit:
            raise InvalidAmountError(
                f"Amount exceeds this account's per-transaction limit of Rs.{per_txn_limit:,.2f}.")

        if self._daily_withdrawn + amount > self.DAILY_WITHDRAWAL_LIMIT:
            raise DailyLimitExceededError(
                f"Daily withdrawal limit of Rs.{self.DAILY_WITHDRAWAL_LIMIT:,.2f} exceeded.")

        total_debit = amount + (self.WITHDRAWAL_FEE if apply_fee else 0)
        self._validate_post_withdrawal_balance(total_debit)

        self.__balance -= total_debit
        self._daily_withdrawn += amount
        if record:
            txn = WithdrawalTransaction(self, amount)
            self._transactions.append(txn)
            return txn

    def check_balance(self):
        self._ensure_active()
        return self.__balance

    def mini_statement(self, count=5):
        return list(reversed(self._transactions))[:count]

    def _record_transfer(self, amount, counterparty, direction):
        txn = TransferTransaction(self, amount, counterparty, direction)
        self._transactions.append(txn)
        return txn

    def block(self):
        self._status = "BLOCKED"

    def unblock(self):
        self._status = "ACTIVE"


class SavingsAccount(Account):
    MIN_BALANCE = 5000
    PER_TXN_LIMIT = 50000
    DAILY_WITHDRAWAL_LIMIT = 100000

    def calculate_withdrawal_limit(self):
        available_above_min = max(0, self.balance - self.MIN_BALANCE)
        return min(self.PER_TXN_LIMIT, available_above_min)

    def _validate_post_withdrawal_balance(self, total_debit):
        if self.balance - total_debit < self.MIN_BALANCE:
            raise InsufficientBalanceError(
                f"Withdrawal would breach the Rs.{self.MIN_BALANCE:,.2f} minimum "
                f"balance required on a Savings Account.")


class CurrentAccount(Account):
    OVERDRAFT_LIMIT = 50000
    PER_TXN_LIMIT = 100000
    DAILY_WITHDRAWAL_LIMIT = 200000

    def calculate_withdrawal_limit(self):
        available_with_overdraft = self.balance + self.OVERDRAFT_LIMIT
        return min(self.PER_TXN_LIMIT, max(0, available_with_overdraft))

    def _validate_post_withdrawal_balance(self, total_debit):
        if self.balance - total_debit < -self.OVERDRAFT_LIMIT:
            raise InsufficientBalanceError(
                f"Withdrawal would exceed the Rs.{self.OVERDRAFT_LIMIT:,.2f} "
                f"overdraft limit on a Current Account.")
