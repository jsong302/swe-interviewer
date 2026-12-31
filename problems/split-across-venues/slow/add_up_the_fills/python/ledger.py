from __future__ import annotations

from collections import Counter, defaultdict

from child import Child
from order import Order
from venue import Venue


class Ledger:
    """The fills of each order."""

    def __init__(self) -> None:
        self._seen: set[tuple[Venue, str]] = set()  # a fill id means nothing without its venue
        self._filled: dict[Order, list[int]] = defaultdict(list)
        self._money: Counter[Order] = Counter()

    def record(self, child: Child, fill_id: str, quantity: int) -> bool:
        """Returns false for a fill that is already here. Fees are charged once, when a fill is first seen."""
        if (child.venue, fill_id) in self._seen:
            return False
        self._seen.add((child.venue, fill_id))
        fee = child.venue.fees.charge(quantity)
        self._filled[child.order].append(quantity)
        self._money[child.order] += child.order.side.after_fee(quantity * child.price, fee)
        return True

    def filled(self, order: Order) -> int:
        return sum(self._filled[order])

    def money(self, order: Order) -> int:
        return self._money[order]
