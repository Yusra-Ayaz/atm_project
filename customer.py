"""Customer class."""

import itertools
from atm_exceptions import InvalidAccountError


class Customer:
    _cust_counter = itertools.count(501)

    def __init__(self, name, contact):
        self.customer_id = f"CUST-{next(Customer._cust_counter)}"
        self.name = name
        self.contact = contact
        self.accounts = []
        self.cards = []

    def add_account(self, account):
        self.accounts.append(account)

    def issue_card(self, pin):
        from card import Card
        card = Card(self, pin)
        self.cards.append(card)
        return card

    def get_account(self, account_number):
        for acc in self.accounts:
            if acc.account_number == account_number:
                return acc
        raise InvalidAccountError(f"No account {account_number} for this customer.")
