from collections import defaultdict

from side import Side


class Account:
    """The cash, the shares and the costs of the strategy."""

    def __init__(self, cash: int) -> None:
        self.cash = cash
        self.costs = 0
        self.value = 0  # what all shares are worth, the sum of `_values`
        self._shares: dict[str, int] = defaultdict(int)
        self._values: dict[str, int] = defaultdict(int)
        self._prices: dict[str, int] = defaultdict(int)

    def trade(self, symbol: str, side: Side, quantity: int, price: int, fee: int) -> None:
        self._shares[symbol] += side.sign * quantity
        self.cash -= side.sign * quantity * price + fee
        self.costs += fee

    def mark(self, symbol: str, price: int) -> None:
        """Values the shares of a symbol at a new price."""
        self._prices[symbol] = price
        value = self.shares(symbol) * price
        self.value += value - self._values[symbol]
        self._values[symbol] = value

    def split(self, symbol: str, ratio: int) -> None:
        """More shares at a lower price."""
        self._shares[symbol] *= ratio
        self.mark(symbol, self._prices[symbol] // ratio)

    def shares(self, symbol: str) -> int:
        return self._shares.get(symbol, 0)
