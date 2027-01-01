from __future__ import annotations

from dataclasses import dataclass

from bar import Bar
from side import Side


@dataclass(eq=False)
class Order:
    """One order of the strategy and what has become of it."""

    number: int
    side: Side
    quantity: int
    limit: int | None  # none for a market order
    arrives: int
    cancelled: int | None = None  # when the cancel arrives
    traded: int = 0
    fee: int = 0

    @property
    def left(self) -> int:
        return self.quantity - self.traded

    def is_open(self, bar: Bar) -> bool:
        """Whether it can trade in this bar, if the price allows it."""
        return self.left > 0 and self.arrives <= bar.start and (self.cancelled is None or bar.start < self.cancelled)

    def price_in(self, bar: Bar) -> int | None:
        """The price it trades at in this bar, or none if the prices do not reach its limit."""
        if self.limit is None:
            return bar.first
        if self.side is Side.BUY:
            return min(bar.first, self.limit) if bar.low < self.limit else None
        return max(bar.first, self.limit) if bar.high > self.limit else None

    def split(self, ratio: int) -> None:
        """Changes what is still to trade into new shares. What has traded stays as it was."""
        self.quantity = self.traded + self.left * ratio
        if self.limit is not None:
            # Down for a buyer and up for a seller, so that the limit never gets worse.
            self.limit = self.limit // ratio if self.side is Side.BUY else -(-self.limit // ratio)

    @property
    def rank(self) -> tuple[int, int]:
        """The order with the lowest rank on its side trades first."""
        limit = self.limit
        if limit is None:
            limit = 10**8 if self.side is Side.BUY else 0
        return -self.side.sign * limit, self.number
