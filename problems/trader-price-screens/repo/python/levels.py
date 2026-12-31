"""One side of an order book."""

from collections.abc import Callable, Iterable


class Levels:
    def __init__(self, best_of: Callable[[Iterable[int]], int]) -> None:
        self._best_of = best_of  # max for bids, min for asks
        self._sizes: dict[int, int] = {}  # by price

    def set(self, price: int, size: int) -> None:
        if size == 0:
            self._sizes.pop(price, None)
        else:
            self._sizes[price] = size

    def replace(self, levels: list[list[int]]) -> None:
        self._sizes = {price: size for price, size in levels}

    def best(self) -> tuple[int, int] | None:
        """The best price and its size."""
        if not self._sizes:
            return None
        price = self._best_of(self._sizes)
        return price, self._sizes[price]
