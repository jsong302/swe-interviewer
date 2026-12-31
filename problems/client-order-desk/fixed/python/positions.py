"""Shares each client holds in each symbol, and shares that could still be filled."""

from collections import defaultdict
from dataclasses import dataclass

from order import Side


@dataclass
class Line:
    held: int = 0  # below zero means sold short
    buying: int = 0
    selling: int = 0

    def open(self, side: Side, shares: int) -> None:
        if side is Side.BUY:
            self.buying += shares
        else:
            self.selling += shares

    @property
    def worst(self) -> int:
        """The largest position, long or short, that the open shares could lead to."""
        return max(abs(self.held + self.buying), abs(self.held - self.selling))


class Positions:
    def __init__(self) -> None:
        self._lines: defaultdict[str, defaultdict[str, Line]] = defaultdict(lambda: defaultdict(Line))

    def open(self, client: str, symbol: str, side: Side, shares: int) -> None:
        """More shares can be filled, or fewer when `shares` is below zero."""
        self._lines[client][symbol].open(side, shares)

    def fill(self, client: str, symbol: str, side: Side, shares: int) -> None:
        line = self._lines[client][symbol]
        line.open(side, -shares)
        line.held += side.sign * shares

    def of(self, client: str) -> dict[str, Line]:
        return self._lines[client]

    def get(self, client: str, symbol: str) -> int:
        return self._lines[client][symbol].held
