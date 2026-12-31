"""Works out how much a client could have at risk, in cents."""

from collections import Counter

from order import Side
from order_store import OrderStore
from positions import Positions
from prices import Prices


class Exposure:
    def __init__(self, orders: OrderStore, positions: Positions, prices: Prices) -> None:
        self._orders = orders
        self._positions = positions
        self._prices = prices

    def of(self, client: str) -> int:
        return self._total(client, {Side.BUY: Counter(), Side.SELL: Counter()})

    def with_more(self, client: str, symbol: str, side: Side, shares: int) -> int:
        """The exposure if the client had this many more shares open."""
        still_open = {Side.BUY: Counter(), Side.SELL: Counter()}
        still_open[side][symbol] = shares
        return self._total(client, still_open)

    def _total(self, client: str, still_open: dict[Side, Counter[str]]) -> int:
        for order in self._orders.working(client):
            still_open[order.side][order.symbol] += order.open
        buys, sells = still_open[Side.BUY], still_open[Side.SELL]
        held = self._positions.of(client)
        total = 0
        for symbol in held.keys() | buys.keys() | sells.keys():
            shares = held.get(symbol, 0)
            worst = max(abs(shares + buys[symbol]), abs(shares - sells[symbol]))
            total += worst * self._prices.latest(symbol)
        return total
