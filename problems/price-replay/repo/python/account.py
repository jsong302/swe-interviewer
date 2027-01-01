from collections import defaultdict

from side import Side


class Account:
    """The cash, the shares and the costs of the strategy."""

    def __init__(self, cash: int) -> None:
        self.cash = cash
        self.costs = 0
        self._shares: dict[str, int] = defaultdict(int)
        self._prices: dict[str, int] = {}

    def trade(self, symbol: str, side: Side, quantity: int, price: int, fee: int) -> None:
        self._shares[symbol] += side.sign * quantity
        self.cash -= side.sign * quantity * price + fee
        self.costs += fee

    def mark(self, symbol: str, price: int) -> None:
        """Sets the price at which the shares of a symbol are valued."""
        self._prices[symbol] = price

    def shares(self, symbol: str) -> int:
        return self._shares.get(symbol, 0)

    def value(self) -> int:
        """What all shares are worth."""
        return sum(shares * self._prices[symbol] for symbol, shares in self._shares.items())
