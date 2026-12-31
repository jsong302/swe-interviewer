from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from child import Child
from order import Order


@dataclass(frozen=True)
class Fill:
    id: str
    quantity: int
    money: int


class Ledger:
    """The fills of each order."""

    def __init__(self) -> None:
        self._fills: dict[Order, list[Fill]] = defaultdict(list)

    def record(self, child: Child, fill_id: str, quantity: int) -> bool:
        """Returns false for a fill that is already here."""
        fills = self._fills[child.order]
        if any(fill.id == fill_id for fill in fills):
            return False
        money = quantity * child.order.side.after_fee(child.price, child.venue.fee)
        fills.append(Fill(fill_id, quantity, money))
        return True

    def filled(self, order: Order) -> int:
        return sum(fill.quantity for fill in self._fills[order])

    def money(self, order: Order) -> int:
        return sum(fill.money for fill in self._fills[order])
