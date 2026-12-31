# stage: 3
from typing import NamedTuple


class Exposure(NamedTuple):
    """Our position in one symbol, and what may still trade on each side."""

    position: int
    buys: int = 0
    sells: int = 0

    def worst(self):
        """All buys and no sells trade, or the other way round. No other mix ends further from 0."""
        return max(self.position + self.buys, self.sells - self.position)

    def with_order(self, side, size):
        """After an order of this size opens. A negative size takes it back."""
        if side == "B":
            return Exposure(self.position, self.buys + size, self.sells)
        return Exposure(self.position, self.buys, self.sells + size)

    def with_trade(self, side, size):
        rest = self.with_order(side, -(self.buys if side == "B" else self.sells))
        return Exposure(self.position + (size if side == "B" else -size), rest.buys, rest.sells)


class LimitCheck:
    """A symbol is treated as a group that holds only itself, so there is one kind of limit."""

    def __init__(self, limits, positions):
        self._limits = dict(limits)  # name -> limit
        self._exposures = {symbol: Exposure(positions.get(symbol, 0)) for symbol in limits}
        self._worst = {symbol: e.worst() for symbol, e in self._exposures.items()}  # name -> worst total
        self._names = {symbol: [symbol] for symbol in limits}  # symbol -> itself and its groups
        self._open = {}  # id -> (symbol, side, size left)

    def addGroup(self, name, symbols, limit):
        self._limits[name] = limit
        self._worst[name] = sum(self._worst[symbol] for symbol in symbols)
        for symbol in symbols:
            self._names[symbol].append(name)

    def send(self, id, symbol, side, size):
        after = self._exposures[symbol].with_order(side, size)
        rise = after.worst() - self._worst[symbol]
        if rise > 0 and any(self._worst[name] + rise > self._limits[name] for name in self._names[symbol]):
            return False
        self._open[id] = (symbol, side, size)
        self._set(symbol, after)
        return True

    def worst(self, name):
        return self._worst[name]

    def fill(self, id, size):
        if id not in self._open:
            return
        symbol, side, left = self._open.pop(id)
        if left > size:
            self._open[id] = (symbol, side, left - size)
        self._set(symbol, self._exposures[symbol].with_trade(side, size))

    def cancel(self, id):
        if id in self._open:
            symbol, side, left = self._open.pop(id)
            self._set(symbol, self._exposures[symbol].with_order(side, -left))

    def setLimit(self, name, limit):
        self._limits[name] = limit

    def _set(self, symbol, exposure):
        """The only place where an exposure changes, so every total moves with it."""
        rise = exposure.worst() - self._worst[symbol]
        self._exposures[symbol] = exposure
        for name in self._names[symbol]:
            self._worst[name] += rise
