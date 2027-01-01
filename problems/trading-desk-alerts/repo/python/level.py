from condition import Condition
from market import Market, What


class Level(Condition):
    """Compares a number of the market with a limit."""

    def __init__(self, market: Market, what: What, symbol: str, above: bool, limit: int) -> None:
        self._market = market
        self._what = what
        self._symbol = symbol
        self._above = above
        self._limit = limit

    def value(self) -> bool | None:
        number = self._market.number(self._what, self._symbol)
        if number is None:
            return None
        return number > self._limit if self._above else number < self._limit
