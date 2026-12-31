import heapq
from collections import defaultdict


class _Ladder:
    """Total size at each price, for one side of the book."""

    def __init__(self, side):
        self._sign = -1 if side == "B" else 1  # heapq puts the smallest first; buyers want the highest
        self._size = {}  # price -> total size, which may be 0 until that price reaches the top
        self._heap = []  # every price in _size, exactly once

    def change(self, price, delta):
        if price not in self._size:
            self._size[price] = 0
            heapq.heappush(self._heap, self._sign * price)
        self._size[price] += delta

    def size_at(self, price):
        return self._size.get(price, 0)

    def best(self):
        """The best price with any size, or None."""
        while self._heap:
            price = self._sign * self._heap[0]
            if self._size[price] > 0:
                return price
            heapq.heappop(self._heap)
            del self._size[price]
        return None


class VenueBook:
    def __init__(self):
        self._orders = {}  # id -> (firm, side, price, size)
        self._ids = defaultdict(set)  # firm -> ids of its live orders
        self._everyone = {side: _Ladder(side) for side in "BS"}
        self._by_firm = {side: {} for side in "BS"}  # side -> firm -> ladder

    def add(self, order_id, firm, side, price, size):
        self._orders[order_id] = (firm, side, price, size)
        self._ids[firm].add(order_id)
        if firm not in self._by_firm[side]:
            self._by_firm[side][firm] = _Ladder(side)
        self._change(firm, side, price, size)

    def cancel(self, order_id):
        if order_id not in self._orders:
            return False
        firm, side, price, size = self._orders.pop(order_id)
        self._ids[firm].remove(order_id)
        self._change(firm, side, price, -size)
        return True

    def cancelFirm(self, firm):
        ids = list(self._ids.get(firm, ()))
        for order_id in ids:
            self.cancel(order_id)
        return len(ids)

    def best(self, side):
        ladder = self._everyone[side]
        price = ladder.best()
        return [] if price is None else [price, ladder.size_at(price)]

    def bestWithout(self, side, firm):
        ladders = self._by_firm[side]
        tops = [ladder.best() for name, ladder in ladders.items() if name != firm]
        prices = [price for price in tops if price is not None]
        if not prices:
            return []
        price = max(prices) if side == "B" else min(prices)
        own = ladders[firm].size_at(price) if firm in ladders else 0
        return [price, self._everyone[side].size_at(price) - own]

    def _change(self, firm, side, price, delta):
        self._everyone[side].change(price, delta)
        self._by_firm[side][firm].change(price, delta)
