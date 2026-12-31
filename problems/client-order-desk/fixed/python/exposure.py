"""Works out how much a client could have at risk, in cents."""

from dataclasses import replace

from order import Side
from positions import Positions
from prices import Prices


class Exposure:
    def __init__(self, positions: Positions, prices: Prices) -> None:
        self._positions = positions
        self._prices = prices

    def of(self, client: str) -> int:
        # Prices move all the time, so only the share counts are kept up to date, never this sum.
        lines = self._positions.of(client)
        return sum(line.worst * self._prices.latest(symbol) for symbol, line in lines.items() if line.worst)

    def increase(self, client: str, symbol: str, side: Side, shares: int) -> int:
        """How much the exposure would grow if the client had this many more shares open."""
        now = self._positions.of(client)[symbol]
        then = replace(now)
        then.open(side, shares)
        return (then.worst - now.worst) * self._prices.latest(symbol)
