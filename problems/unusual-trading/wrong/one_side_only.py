# stage: 1
from collections import OrderedDict, deque
from dataclasses import dataclass


@dataclass(frozen=True, eq=False)
class Trade:
    id: str
    time: int
    price: int
    qty: int


class TradeWindow:
    """Volume, highest and lowest price of the trades in the last `length` ms, and the alerts that follow from them."""

    def __init__(self, length, max_volume, max_range):
        self.length = length
        self.max_volume = max_volume
        self.max_range = max_range
        self.trades = OrderedDict()  # id -> trade, oldest first
        self.total = 0
        self.highs = deque()  # the highest trade, then the highest of those after it, and so on
        self.lows = deque()  # the same for the lowest

    def onTrade(self, id, time, price, qty):
        self._drop_old(time)
        trade = Trade(id, time, price, qty)
        self.trades[id] = trade
        self.total += qty
        self._rank(trade)

    def cancel(self, id, now):
        self._drop_old(now)
        trade = self.trades.pop(id, None)
        if trade is None:
            return False
        self.total -= trade.qty
        if trade in self.lows:
            self.lows.remove(trade)
        self.highs.clear()
        for other in self.trades.values():
            while self.highs and self.highs[-1].price <= other.price:
                self.highs.pop()
            self.highs.append(other)
        return True

    def volume(self, now):
        self._drop_old(now)
        return self.total

    def high(self, now):
        self._drop_old(now)
        return self.highs[0].price if self.highs else None

    def low(self, now):
        self._drop_old(now)
        return self.lows[0].price if self.lows else None

    def alerts(self, now):
        self._drop_old(now)
        found = []
        if self.total > self.max_volume:
            found.append("volume")
        if self.highs and self.lows and self.highs[0].price - self.lows[0].price > self.max_range:
            found.append("range")
        return found

    def _rank(self, trade):
        while self.highs and self.highs[-1].price <= trade.price:
            self.highs.pop()
        self.highs.append(trade)
        while self.lows and self.lows[-1].price >= trade.price:
            self.lows.pop()
        self.lows.append(trade)

    def _drop_old(self, now):
        while self.trades:
            oldest = next(iter(self.trades.values()))
            if now - oldest.time < self.length:
                break
            del self.trades[oldest.id]
            self.total -= oldest.qty
            for ranked in (self.highs, self.lows):
                if ranked and ranked[0] is oldest:
                    ranked.popleft()
