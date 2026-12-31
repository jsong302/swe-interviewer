"""One side of an order book."""


class Levels:
    def __init__(self, sign: int) -> None:
        self._sign = sign  # 1 when the lowest price is the best, -1 when the highest is
        self._sizes: dict[int, int] = {}  # by price
        self._best: int | None = None

    def set(self, price: int, size: int) -> None:
        if size == 0:
            self._sizes.pop(price, None)
            return
        self._sizes[price] = size
        if self._best is None or self._sign * price < self._sign * self._best:
            self._best = price

    def replace(self, levels: list[list[int]]) -> None:
        self._sizes = {price: size for price, size in levels}
        self._best = min(self._sizes, key=lambda price: self._sign * price, default=None)

    def best(self) -> tuple[int, int] | None:
        """The best price and its size."""
        if self._best not in self._sizes:
            return None
        return self._best, self._sizes[self._best]
