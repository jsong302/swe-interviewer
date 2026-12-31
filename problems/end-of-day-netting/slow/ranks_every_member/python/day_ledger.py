"""What was booked on one day: who gets or owes shares and cash."""

from collections import defaultdict

from fees import fee
from trade import Trade


class DayLedger:
    def __init__(self) -> None:
        self._shares: defaultdict[str, defaultdict[str, int]] = defaultdict(lambda: defaultdict(int))
        self._cash: defaultdict[str, int] = defaultdict(int)

    def book(self, trade: Trade) -> None:
        self._add(trade, 1)

    def take_back(self, trade: Trade) -> None:
        self._add(trade, -1)

    def shares(self, member: str, symbol: str) -> int:
        return self._shares[member][symbol]

    def cash(self, member: str) -> int:
        return self._cash[member]

    def symbols(self, member: str) -> list[str]:
        """The symbols with an entry for this member, from A to Z."""
        return sorted(self._shares[member])

    def most_owing(self, count: int) -> list[str]:
        """The members who owe the most cash, the largest debt first."""
        owing = sorted((cash, member) for member, cash in self._cash.items() if cash < 0)
        return [member for _, member in owing[:count]]

    def _add(self, trade: Trade, sign: int) -> None:
        cost = fee(trade.value)
        self._shares[trade.buyer][trade.symbol] += sign * trade.qty
        self._shares[trade.seller][trade.symbol] -= sign * trade.qty
        self._cash[trade.buyer] += sign * (-trade.value - cost)
        self._cash[trade.seller] += sign * (trade.value - cost)
