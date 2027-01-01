from itertools import islice

from account import Account
from journal import Journal


class Calls:
    """The open margin calls, in the order they were opened."""

    def __init__(self, extra: int, journal: Journal) -> None:
        self._extra = extra
        self._journal = journal
        self._targets: dict[Account, int] = {}

    def target(self, account: Account) -> int:
        need = account.need()
        return need + (need * self._extra + 99) // 100

    def review(self, account: Account) -> None:
        """Opens or ends the margin call of a client, if it is time to."""
        if account in self._targets:
            if account.worth() >= self._targets[account]:
                del self._targets[account]
                self._journal.write(f"MET {account.client}")
        elif account.worth() < account.need():
            self._targets[account] = self.target(account)
            self._journal.write(f"CALL {self._text(account)}")

    def amount(self, account: Account) -> int:
        """What the client still has to send, or 0 without an open call."""
        return self._targets[account] - account.worth() if account in self._targets else 0

    def first(self, count: int) -> list[str]:
        return [self._text(account) for account in islice(self._targets, count)]

    def _text(self, account: Account) -> str:
        return f"{account.client} {self.amount(account)}"
