# stage: 2
class Position:
    def __init__(self):
        self.side, self.lots = 1, []

    def fill(self, qty, price):
        side, left, profit = (1 if qty > 0 else -1), abs(qty), 0
        while left and self.lots and side != self.side:
            lot = self.lots[0]
            n = min(left, lot[1])
            profit += self.side * n * (price - lot[0])
            lot[1] -= n
            left -= n
            if not lot[1]:
                self.lots.pop(0)
        if left:
            self.side = side
            self.lots.append([price, left])
        return profit

    def openProfit(self, mark):
        return sum(self.side * n * (mark - p) for p, n in self.lots)
