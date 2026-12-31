from __future__ import annotations

from dataclasses import dataclass

from order import Order
from venue import Venue


@dataclass(eq=False)
class Child:
    """The part of an order that went to one venue."""

    number: int
    order: Order
    venue: Venue
    quantity: int
    price: int
    filled: int = 0
    total: int | None = None  # what the venue filled altogether, known once it is done

    @property
    def is_done(self) -> bool:
        return self.total is not None

    @property
    def open(self) -> int:
        """Shares that may still be reported as filled."""
        expected = self.quantity if self.total is None else self.total
        return expected - self.filled

    def finish(self, total: int) -> bool:
        if self.is_done or not self.filled <= total <= self.quantity:
            return False
        self.total = total
        return True

    def __str__(self) -> str:
        return f"{self.number} {self.venue.name} {self.quantity} {self.price}"
