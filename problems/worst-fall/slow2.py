# stage: 3
class PriceHistory:
    """Sums up each second, and goes through the whole second again after a correction."""

    SIZE = 1 << 17

    def __init__(self):
        self.trades = {}
        self.where = {}
        self.tree = [None] * (2 * self.SIZE)

    def onTrade(self, id, second, price):
        self.where[id] = second
        self.trades.setdefault(second, {})[id] = price
        self._climb(second, self._join(self.tree[self.SIZE + second], (price, price, 0)))

    def worstFall(self, start, end):
        i, j = start + self.SIZE, end + self.SIZE + 1
        before = after = None
        while i < j:
            if i & 1:
                before = self._join(before, self.tree[i])
                i += 1
            if j & 1:
                j -= 1
                after = self._join(self.tree[j], after)
            i >>= 1
            j >>= 1
        whole = self._join(before, after)
        return whole[2] if whole else 0

    def correct(self, id, price):
        if id not in self.where:
            return False
        self.trades[self.where[id]][id] = price
        self._again(self.where[id])
        return True

    def cancel(self, id):
        if id not in self.where:
            return False
        second = self.where.pop(id)
        del self.trades[second][id]
        self._again(second)
        return True

    def _again(self, second):
        total = None
        for p in self.trades[second].values():
            total = self._join(total, (p, p, 0))
        self._climb(second, total)

    def _climb(self, second, value):
        i = self.SIZE + second
        self.tree[i] = value
        while i > 1:
            i >>= 1
            self.tree[i] = self._join(self.tree[2 * i], self.tree[2 * i + 1])

    @staticmethod
    def _join(a, b):
        if a is None or b is None:
            return a or b
        return (max(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2], a[0] - b[1]))
