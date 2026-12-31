"""One side of an order book."""

from heapq import heapify, heappop, heappush


class Levels:
    def __init__(self, sign: int) -> None:
        self._sign = sign  # 1 when the lowest price is the best, -1 when the highest is
        self._sizes: dict[int, int] = {}  # by price
        self._heap: list[int] = []  # sign * price, and may still hold prices that are gone

    def set(self, price: int, size: int) -> None:
        if size == 0:
            self._sizes.pop(price, None)
            return
        if price not in self._sizes:
            heappush(self._heap, self._sign * price)
        self._sizes[price] = size

    def replace(self, levels: list[list[int]]) -> None:
        self._sizes = {price: size for price, size in levels}
        self._heap = [self._sign * price for price in self._sizes]
        heapify(self._heap)

    def best(self) -> tuple[int, int] | None:
        """The best price and its size."""
        while self._heap:
            price = self._sign * self._heap[0]
            if price in self._sizes:
                return price, self._sizes[price]
            heappop(self._heap)
        return None
