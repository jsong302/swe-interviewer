# stage: 3
class Position:
    def __init__(self):
        self.side, self.lots, self.shares, self.cost = 1, [], 0, 0

    def fill(self, qty, price):
        side, left, profit = (1 if qty > 0 else -1), abs(qty), 0
        while left and self.lots and side != self.side:
            n, earned = self._take(0, left, price)
            profit += earned
            left -= n
        if left:
            self.side = side
            self.lots.append([price, left])
            self.shares += left
            self.cost += left * price
        return profit

    def openProfit(self, mark):
        return self.side * (self.shares * mark - self.cost)

    def closeWorst(self, qty, price):
        profit = 0
        while qty and self.lots:
            i = max(range(len(self.lots)), key=lambda k: self.side * self.lots[k][0])
            n, earned = self._take(i, qty, price)
            profit += earned
            qty -= n
        return profit

    def _take(self, i, qty, price):
        lot = self.lots[i]
        n = min(qty, lot[1])
        lot[1] -= n
        self.shares -= n
        self.cost -= n * lot[0]
        if not lot[1]:
            self.lots.pop(i)
        return n, self.side * n * (price - lot[0])
