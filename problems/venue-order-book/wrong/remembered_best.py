# stage: 2
from collections import defaultdict


class VenueBook:
    """Remembers the best price, and forgets to refresh it when a whole firm leaves."""

    def __init__(self):
        self.orders, self.ids = {}, defaultdict(set)
        self.levels = {"B": defaultdict(int), "S": defaultdict(int)}
        self.top = {"B": None, "S": None}

    def _refresh(self, side):
        prices = [p for p, size in self.levels[side].items() if size]
        self.top[side] = None if not prices else max(prices) if side == "B" else min(prices)

    def add(self, id, firm, side, price, size):
        self.orders[id] = (firm, side, price, size)
        self.ids[firm].add(id)
        self.levels[side][price] += size
        top = self.top[side]
        if top is None or (price > top if side == "B" else price < top):
            self.top[side] = price

    def _drop(self, id):
        firm, side, price, size = self.orders.pop(id)
        self.ids[firm].discard(id)
        self.levels[side][price] -= size
        return side, price

    def cancel(self, id):
        if id not in self.orders:
            return False
        side, price = self._drop(id)
        if price == self.top[side] and not self.levels[side][price]:
            self._refresh(side)
        return True

    def cancelFirm(self, firm):
        return len([self._drop(id) for id in list(self.ids[firm])])

    def best(self, side):
        price = self.top[side]
        return [] if price is None else [price, self.levels[side][price]]
