"""Works out how much a client could have at risk, in cents."""

from dataclasses import replace

from order import Side
from positions import Positions
from prices import Prices


class Exposure:
    def __init__(self, positions: Positions, prices: Prices) -> None:
        self._positions = positions
        self._prices = prices
        self._totals: dict[str, int] = {}

    def of(self, client: str) -> int:
        if client not in self._totals:
            lines = self._positions.of(client)
            self._totals[client] = sum(line.worst * self._prices.latest(s) for s, line in lines.items() if line.worst)
        return self._totals[client]

    def changed(self, client: str) -> None:
        self._totals.pop(client, None)

    def increase(self, client: str, symbol: str, side: Side, shares: int) -> int:
        """How much the exposure would grow if the client had this many more shares open."""
        now = self._positions.of(client)[symbol]
        then = replace(now)
        then.open(side, shares)
        return (then.worst - now.worst) * self._prices.latest(symbol)
