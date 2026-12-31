# stage: 2
from collections import OrderedDict

ALL = 1 << 62  # the visible part of an order that hides nothing


class _Order:
    __slots__ = ("id", "side", "price", "show", "left", "visible")

    def __init__(self, id, side, price, show, left):
        self.id = id
        self.side = side
        self.price = price
        self.show = show  # most that may be visible at one time
        self.left = left  # everything still to trade, visible or not
        self.visible = 0  # the part that stands in line now


def _rank(side, price):
    """Orders with the lowest rank trade first."""
    return -price if side == "B" else price


class _Side:
    def __init__(self):
        self._lines = {}  # rank -> {id: order}

    def join(self, rank, order):
        order.visible = min(order.show, order.left)
        self._lines.setdefault(rank, OrderedDict())[order.id] = order

    def leave(self, rank, order):
        del self._lines[rank][order.id]
        if not self._lines[rank]:
            del self._lines[rank]

    def first(self, worst_rank):
        best = min(self._lines, default=None)
        if best is None or best > worst_rank:
            return None
        return next(iter(self._lines[best].values()))


class SmallExchange:
    def __init__(self):
        self._sides = {"B": _Side(), "S": _Side()}
        self._waiting = {}  # id -> order

    def submit(self, id, side, price, size):
        return self.submitPart(id, side, price, size, ALL)

    def submitPart(self, id, side, price, size, show):
        other = "S" if side == "B" else "B"
        trades = []
        while size and (first := self._sides[other].first(_rank(other, price))):
            traded = min(size, first.visible)
            trades.append([first.id, first.price, traded])
            size -= traded
            self._take(first, traded)
        if size:
            order = self._waiting[id] = _Order(id, side, price, show, size)
            self._sides[side].join(_rank(side, price), order)
        return trades

    def cancel(self, id):
        order = self._waiting.pop(id, None)
        if order is None:
            return 0
        self._sides[order.side].leave(_rank(order.side, order.price), order)
        return order.left

    def change(self, id, price, size):
        order = self._waiting.get(id)
        if order is None:
            return []
        if price == order.price and size <= order.left:
            order.left = size
            order.visible = min(order.visible, size)
            return []
        self.cancel(id)
        return self.submitPart(id, order.side, price, size, order.show)

    def _take(self, order, traded):
        order.left -= traded
        order.visible -= traded
        if order.visible == 0:
            side, rank = self._sides[order.side], _rank(order.side, order.price)
            side.leave(rank, order)
            if order.left:
                side.join(rank, order)  # the next part starts at the back
            else:
                del self._waiting[order.id]
