"""Custom exceptions for the ATM System."""


class ATMException(Exception):
    """Base class for all ATM-related errors."""
    pass


class InvalidPINError(ATMException):
    pass


class CardBlockedError(ATMException):
    pass


class InsufficientBalanceError(ATMException):
    pass


class InsufficientATMFundsError(ATMException):
    pass


class InvalidAmountError(ATMException):
    pass


class AccountInactiveError(ATMException):
    pass


class DailyLimitExceededError(ATMException):
    pass


class InvalidAccountError(ATMException):
    pass


class UnsupportedDenominationError(ATMException):
    pass
