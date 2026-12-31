# stage: 1
from collections import deque
from heapq import heappop, heappush


class Lot:
    __slots__ = ("price", "shares")

    def __init__(self, price, shares):
        self.price = price
        self.shares = shares  # still open; 0 means closed


class Position:
    def __init__(self):
        self.side = 1  # 1 when long, -1 when short; only meaningful while shares > 0
        self.shares = 0
        self.cost = 0  # sum of shares * price over the open lots
        self.opened = 0
        # Every open lot is in both orders. A lot closed through one order stays
        # in the other with 0 shares until it reaches the front.
        self.oldest = deque()
        self.worst = []  # heap of (-side * price, age, lot)

    def fill(self, qty, price):
        side, left, profit = (1 if qty > 0 else -1), abs(qty), 0
        if side != self.side:
            closing = min(left, self.shares)
            profit = self._close(closing, price, lambda: self.oldest[0], self.oldest.popleft)
            if closing:
                return profit
        if left:
            self._open(side, left, price)
        return profit

    def closeWorst(self, qty, price):
        closing = min(qty, self.shares)
        return self._close(closing, price, lambda: self.worst[0][-1], lambda: heappop(self.worst))

    def openProfit(self, mark):
        return self.side * (self.shares * mark - self.cost)

    def _open(self, side, shares, price):
        lot = Lot(price, shares)
        self.side = side
        self.shares += shares
        self.cost += shares * price
        self.opened += 1
        self.oldest.append(lot)
        heappush(self.worst, (-side * price, self.opened, lot))

    def _close(self, qty, price, first, drop_first):
        """Close qty open shares, taking lots in the order given by the two callbacks."""
        profit = 0
        while qty:
            lot = first()
            n = min(qty, lot.shares)
            profit += self.side * n * (price - lot.price)
            lot.shares -= n
            self.shares -= n
            self.cost -= n * lot.price
            qty -= n
            if lot.shares == 0:
                drop_first()
        if self.shares == 0:
            self.oldest.clear()
            self.worst.clear()
        return profit
