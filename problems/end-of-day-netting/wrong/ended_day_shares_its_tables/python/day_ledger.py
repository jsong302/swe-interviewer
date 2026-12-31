"""What was booked on one day: who gets or owes shares and cash."""

from bisect import bisect_left, insort
from collections import defaultdict

from fees import fee
from trade import Trade


class DayLedger:
    def __init__(self) -> None:
        self._shares: defaultdict[str, defaultdict[str, int]] = defaultdict(lambda: defaultdict(int))
        self._cash: defaultdict[str, int] = defaultdict(int)
        self._owing: list[tuple[int, str]] = []  # cash below zero and member, always sorted

    def book(self, trade: Trade) -> None:
        self._add(trade, 1)

    def take_back(self, trade: Trade) -> None:
        self._add(trade, -1)

    def clear(self) -> None:
        self._shares.clear()
        self._cash.clear()
        self._owing.clear()

    def shares(self, member: str, symbol: str) -> int:
        return self._shares[member][symbol]

    def cash(self, member: str) -> int:
        return self._cash[member]

    def symbols(self, member: str) -> list[str]:
        """The symbols with an entry for this member, from A to Z."""
        return sorted(self._shares[member])

    def most_owing(self, count: int) -> list[str]:
        """The members who owe the most cash, the largest debt first."""
        return [member for _, member in self._owing[:count]]

    def _add(self, trade: Trade, sign: int) -> None:
        cost = fee(trade.value)
        self._shares[trade.buyer][trade.symbol] += sign * trade.qty
        self._shares[trade.seller][trade.symbol] -= sign * trade.qty
        self._add_cash(trade.buyer, sign * (-trade.value - cost))
        self._add_cash(trade.seller, sign * (trade.value - cost))

    def _add_cash(self, member: str, amount: int) -> None:
        before = self._cash[member]
        after = self._cash[member] = before + amount
        if before < 0:
            del self._owing[bisect_left(self._owing, (before, member))]
        if after < 0:
            insort(self._owing, (after, member))
