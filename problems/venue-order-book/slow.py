# stage: 2
from collections import defaultdict


class VenueBook:
    def __init__(self):
        self.orders, self.ids = {}, defaultdict(set)
        self.levels = {"B": defaultdict(int), "S": defaultdict(int)}

    def add(self, id, firm, side, price, size):
        self.orders[id] = (firm, side, price, size)
        self.ids[firm].add(id)
        self.levels[side][price] += size

    def cancel(self, id):
        if id not in self.orders:
            return False
        firm, side, price, size = self.orders.pop(id)
        self.ids[firm].discard(id)
        self.levels[side][price] -= size
        if not self.levels[side][price]:
            del self.levels[side][price]
        return True

    def cancelFirm(self, firm):
        return sum(self.cancel(id) for id in list(self.ids[firm]))

    def best(self, side):
        level = self.levels[side]
        if not level:
            return []
        price = max(level) if side == "B" else min(level)
        return [price, level[price]]
