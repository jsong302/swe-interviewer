from __future__ import annotations

from child import Child
from order import Order
from side import Side
from venue import Venue


class Children:
    """All children ever sent."""

    def __init__(self) -> None:
        self._all: list[Child] = []

    def send(self, order: Order, venue: Venue, quantity: int, price: int) -> Child:
        child = Child(len(self._all) + 1, order, venue, quantity, price)
        self._all.append(child)
        return child

    def find(self, number: int) -> Child | None:
        return self._all[number - 1] if 1 <= number <= len(self._all) else None

    def open_for(self, order: Order) -> int:
        return sum(child.open for child in self._all if child.order is order)

    def open_at(self, venue: Venue, side: Side, price: int) -> int:
        """Our open shares that count against what a venue shows."""
        return sum(
            child.open
            for child in self._all
            if child.venue is venue and child.order.side is side and child.price == price
        )
