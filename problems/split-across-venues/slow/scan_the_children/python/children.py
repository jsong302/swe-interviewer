from __future__ import annotations

from collections import Counter

from child import Child
from order import Order
from side import Side
from venue import Venue


class Children:
    """All children ever sent. Every change to a child's open shares goes through here, to keep the counts right."""

    def __init__(self) -> None:
        self._all: list[Child] = []
        self._open_for: Counter[Order] = Counter()
        self._open_at: Counter[tuple[Venue, Side, int]] = Counter()

    def send(self, order: Order, venue: Venue, quantity: int, price: int) -> Child:
        child = Child(len(self._all) + 1, order, venue, quantity, price)
        self._all.append(child)
        self._count(child, child.open)
        return child

    def fill(self, child: Child, quantity: int) -> None:
        child.filled += quantity
        self._count(child, -quantity)

    def finish(self, child: Child, total: int) -> bool:
        before = child.open
        if not child.finish(total):
            return False
        self._count(child, child.open - before)
        return True

    def find(self, number: int) -> Child | None:
        return self._all[number - 1] if 1 <= number <= len(self._all) else None

    def open_for(self, order: Order) -> int:
        return self._open_for[order]

    def open_at(self, venue: Venue, side: Side, price: int) -> int:
        """Our open shares that count against what a venue shows."""
        return sum(child.open for child in self._all if child.venue is venue and child.order.side is side and child.price == price)

    def _count(self, child: Child, change: int) -> None:
        self._open_for[child.order] += change
        self._open_at[child.venue, child.order.side, child.price] += change
