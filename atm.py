"""ATM class: cash inventory, denomination dispensing, session operations."""

from atm_exceptions import (
    InvalidAmountError,
    InsufficientATMFundsError,
    UnsupportedDenominationError,
)


class ATM:
    MIN_WITHDRAWAL = 500
    MAX_WITHDRAWAL_PER_TXN = 50000

    def __init__(self, bank, cash_inventory=None):
        self.bank = bank
        self.cash = cash_inventory or {500: 10, 1000: 20, 5000: 10}

    def total_cash(self):
        return sum(denom * count for denom, count in self.cash.items())

    def _find_dispense_combination(self, amount):
        """Backtracking search for a valid note combination."""
        denoms = sorted(self.cash.keys(), reverse=True)
        result = {}

        def backtrack(i, remaining):
            if remaining == 0:
                return True
            if i >= len(denoms):
                return False
            denom = denoms[i]
            max_count = min(self.cash[denom], remaining // denom)
            for count in range(max_count, -1, -1):
                if backtrack(i + 1, remaining - denom * count):
                    if count:
                        result[denom] = count
                    return True
            return False

        return result if backtrack(0, amount) else None

    def _dispense(self, combination):
        for denom, count in combination.items():
            self.cash[denom] -= count

    def authenticate(self, card, pin):
        card.verify_pin(pin)
        return True

    def withdraw(self, account, amount):
        if amount % 1 != 0:
            raise InvalidAmountError("Withdrawal amount must be a whole number.")
        if amount < self.MIN_WITHDRAWAL:
            raise InvalidAmountError(f"Minimum withdrawal is Rs.{self.MIN_WITHDRAWAL}.")
        if amount > self.MAX_WITHDRAWAL_PER_TXN:
            raise InvalidAmountError(
                f"Maximum withdrawal per transaction is Rs.{self.MAX_WITHDRAWAL_PER_TXN:,}.")
        if amount > self.total_cash():
            raise InsufficientATMFundsError("ATM has insufficient cash. Please try another amount.")

        combination = self._find_dispense_combination(amount)
        if combination is None:
            raise UnsupportedDenominationError(
                "ATM cannot dispense this exact amount with available denominations. "
                "Please try a different amount.")

        txn = account.withdraw(amount)
        self._dispense(combination)
        return txn, combination

    def deposit(self, account, amount):
        return account.deposit(amount)

    def transfer(self, sender_account, receiver_account_number, amount):
        return self.bank.transfer(sender_account, receiver_account_number, amount)

    def change_pin(self, account, old_pin, new_pin):
        return account.change_pin(old_pin, new_pin)

    def mini_statement(self, account):
        return account.mini_statement(5)
