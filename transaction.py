"""Transaction hierarchy: Transaction (abstract) -> Deposit/Withdrawal/Transfer."""

from abc import ABC, abstractmethod
from datetime import datetime
import itertools


class Transaction(ABC):
    """Abstract base class for every kind of transaction."""

    _id_counter = itertools.count(1001)

    def __init__(self, account, amount):
        self.transaction_id = f"TXN-{next(Transaction._id_counter)}"
        self.amount = amount
        self.timestamp = datetime.now()
        self.account = account
        self.status = "SUCCESS"

    @abstractmethod
    def signed_amount(self):
        """Positive for money in, negative for money out."""
        raise NotImplementedError

    @abstractmethod
    def label(self):
        """Short type label, e.g. 'DEPOSIT'."""
        raise NotImplementedError

    def __str__(self):
        sign = "+" if self.signed_amount() >= 0 else "-"
        return (f"{self.transaction_id} | {self.label():<10} | "
                f"{sign}{abs(self.signed_amount()):,.2f} | "
                f"{self.timestamp.strftime('%d-%b %H:%M')} | {self.status}")


class DepositTransaction(Transaction):
    def signed_amount(self):
        return self.amount

    def label(self):
        return "DEPOSIT"


class WithdrawalTransaction(Transaction):
    def signed_amount(self):
        return -self.amount

    def label(self):
        return "WITHDRAWAL"


class TransferTransaction(Transaction):
    """direction: 'DEBIT' for sender's record, 'CREDIT' for receiver's."""

    def __init__(self, account, amount, counterparty_account, direction):
        super().__init__(account, amount)
        self.counterparty_account = counterparty_account
        self.direction = direction

    def signed_amount(self):
        return -self.amount if self.direction == "DEBIT" else self.amount

    def label(self):
        return "TRANSFER"
