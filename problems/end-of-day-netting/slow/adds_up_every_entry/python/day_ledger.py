"""What was booked on one day: who gets or owes shares and cash."""

from dataclasses import dataclass

from fees import fee
from trade import Trade


@dataclass(frozen=True)
class Entry:
    member: str
    symbol: str
    shares: int  # above zero: the member receives them
    cash: int


class DayLedger:
    def __init__(self) -> None:
        self._entries: list[Entry] = []

    def book(self, trade: Trade) -> None:
        self._add(trade, 1)

    def take_back(self, trade: Trade) -> None:
        self._add(trade, -1)

    def _add(self, trade: Trade, sign: int) -> None:
        cost = fee(trade.value)
        self._entries.append(Entry(trade.buyer, trade.symbol, sign * trade.qty, sign * (-trade.value - cost)))
        self._entries.append(Entry(trade.seller, trade.symbol, -sign * trade.qty, sign * (trade.value - cost)))

    def shares(self, member: str, symbol: str) -> int:
        return sum(e.shares for e in self._entries if e.member == member and e.symbol == symbol)

    def cash(self, member: str) -> int:
        return sum(e.cash for e in self._entries if e.member == member)

    def symbols(self, member: str) -> list[str]:
        """The symbols with an entry for this member, from A to Z."""
        return sorted({e.symbol for e in self._entries if e.member == member})

    def most_owing(self, count: int) -> list[str]:
        """The members who owe the most cash, the largest debt first."""
        members = {e.member for e in self._entries}
        owing = [(cash, member) for member in members if (cash := self.cash(member)) < 0]
        return [member for _, member in sorted(owing)[:count]]
