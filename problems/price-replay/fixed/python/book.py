from __future__ import annotations

from collections import deque
from heapq import heapify, heappop, heappush

from bar import Bar
from order import Order
from side import Side


class Book:
    """The orders of one symbol.

    Orders wait in `_on_the_way` until a bar starts after they arrive. Then they move to their side, where the one that
    trades first is on top. Finished and cancelled orders are dropped when they get there.
    """

    def __init__(self) -> None:
        self._on_the_way: deque[Order] = deque()  # the delay is always the same, so the first one sent arrives first
        self._sides: dict[Side, list[tuple[tuple[int, int, int], Order]]] = {side: [] for side in Side}

    def add(self, order: Order) -> None:
        self._on_the_way.append(order)

    def start(self, bar: Bar) -> None:
        """Lets in the orders that arrived before the bar."""
        while self._on_the_way and self._on_the_way[0].arrives <= bar.start:
            order = self._on_the_way.popleft()
            heappush(self._sides[order.side], (order.rank, order))

    def first(self, side: Side, bar: Bar) -> Order | None:
        """The order on one side that trades next in this bar, if the price allows it."""
        waiting = self._sides[side]
        while waiting and not waiting[0][1].is_open(bar):
            heappop(waiting)
        return waiting[0][1] if waiting else None

    def split(self, ratio: int) -> None:
        for order in self._on_the_way:
            order.split(ratio)
        for side, waiting in self._sides.items():
            orders = [order for _, order in waiting]
            for order in orders:
                order.split(ratio)
            # Rounding can make two limits equal, and then the older order goes first.
            self._sides[side] = [(order.rank, order) for order in orders]
            heapify(self._sides[side])
