"""The latest price of each symbol, in cents."""


class Prices:
    def __init__(self) -> None:
        self._latest: dict[str, int] = {}

    def update(self, symbol: str, price: int) -> None:
        self._latest[symbol] = price

    def known(self, symbol: str) -> bool:
        return symbol in self._latest

    def latest(self, symbol: str) -> int:
        return self._latest[symbol]
