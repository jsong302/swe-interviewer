import math
from collections.abc import Iterable
from itertools import islice

from account import Account
from journal import Journal


class Calls:
    """The open margin calls, in the order they were opened."""

    def __init__(self, extra: int, journal: Journal) -> None:
        self._extra = extra
        self._journal = journal
        self._open: dict[Account, None] = {}  # used as a set that keeps its order

    def target(self, account: Account) -> int:
        return account.need + math.ceil(account.need * self._extra / 100)

    def review(self, accounts: Iterable[Account]) -> None:
        """Opens and ends the margin calls of these clients, where it is time to."""
        for account in sorted(filter(self._is_due, accounts), key=lambda account: account.number):
            if account in self._open:
                del self._open[account]
                self._journal.write(f"MET {account.client}")
            else:
                self._open[account] = None
                self._journal.write(f"CALL {self._text(account)}")

    def _is_due(self, account: Account) -> bool:
        if account in self._open:
            return account.worth >= self.target(account)
        return account.worth < account.need

    def amount(self, account: Account) -> int:
        """What the client still has to send, or 0 without an open call."""
        return self.target(account) - account.worth if account in self._open else 0

    def first(self, count: int) -> list[str]:
        return [self._text(account) for account in islice(self._open, count)]

    def _text(self, account: Account) -> str:
        return f"{account.client} {self.amount(account)}"
