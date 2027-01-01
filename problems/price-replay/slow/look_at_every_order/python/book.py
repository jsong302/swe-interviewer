from bar import Bar
from order import Order
from side import Side


class Book:
    """The orders of one symbol."""

    def __init__(self) -> None:
        self._orders: list[Order] = []

    def add(self, order: Order) -> None:
        self._orders.append(order)

    def split(self, ratio: int) -> None:
        for order in self._orders:
            order.split(ratio)

    def open_orders(self, side: Side, bar: Bar) -> list[Order]:
        """The orders on one side that are open in this bar, in the order in which they trade."""
        self._orders = [order for order in self._orders if order.left > 0]
        found = [order for order in self._orders if order.side is side and order.is_open(bar)]
        return sorted(found, key=lambda order: order.rank)
