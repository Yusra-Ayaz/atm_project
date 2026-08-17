"""Card class: handles ATM card authentication and blocking."""

import itertools
from atm_exceptions import CardBlockedError, InvalidPINError


class Card:
    _card_counter = itertools.count(4000_0000_0000_0001)

    def __init__(self, customer, pin):
        self.card_number = str(next(Card._card_counter))
        self.customer = customer
        self.__pin = str(pin)
        self.status = "ACTIVE"
        self.failed_attempts = 0
        self.linked_accounts = []

    def link_account(self, account):
        self.linked_accounts.append(account)

    def verify_pin(self, pin):
        if self.status == "BLOCKED":
            raise CardBlockedError("This card is blocked. Please contact your bank.")
        if self.__pin == str(pin):
            self.failed_attempts = 0
            return True
        self.failed_attempts += 1
        if self.failed_attempts >= 3:
            self.status = "BLOCKED"
            raise CardBlockedError("3 incorrect attempts. Card is now BLOCKED.")
        raise InvalidPINError(
            f"Incorrect PIN. {3 - self.failed_attempts} attempt(s) remaining.")

    def change_pin(self, old_pin, new_pin):
        if self.__pin != str(old_pin):
            raise InvalidPINError("Old card PIN is incorrect.")
        self.__pin = str(new_pin)
