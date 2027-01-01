from collections import defaultdict

from side import Side


class Account:
    """The cash, the shares and the costs of the strategy."""

    def __init__(self, cash: int) -> None:
        self.cash = cash
        self.costs = 0
        self._shares: dict[str, int] = defaultdict(int)
        self._values: dict[str, int] = defaultdict(int)

    def trade(self, symbol: str, side: Side, quantity: int, price: int, fee: int) -> None:
        self._shares[symbol] += side.sign * quantity
        self.cash -= side.sign * quantity * price + fee
        self.costs += fee

    def mark(self, symbol: str, price: int) -> None:
        """Values the shares of a symbol at a new price."""
        self._values[symbol] = self.shares(symbol) * price

    @property
    def value(self) -> int:
        """What all shares are worth."""
        return sum(self._values.values())

    def split(self, symbol: str, ratio: int) -> None:
        """More shares, worth the same together until the next price."""
        self._shares[symbol] *= ratio

    def shares(self, symbol: str) -> int:
        return self._shares.get(symbol, 0)
