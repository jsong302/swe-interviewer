from fractions import Fraction
from math import floor


def nearest(x):
    return floor(x + Fraction(1, 2))


class PositionBook:
    """Keeps every event and works each answer out again from the first one."""

    def __init__(self, commission):
        self.rate = Fraction(commission, 100)
        self.events = []

    def _replay(self, symbol):
        held, cost, profits = 0, 0, []
        for kind, name, n, price in self.events:
            if name != symbol:
                continue
            fee = nearest(self.rate * n)
            if kind == "buy":
                held, cost = held + n, cost + n * price + fee
            elif kind == "split":
                held *= n
            else:
                out = nearest(Fraction(n, held) * cost)
                profits.append(n * price - fee - out)
                held, cost = held - n, cost - out
        return held, cost, profits

    def buy(self, symbol, qty, price):
        self.events.append(("buy", symbol, qty, price))

    def sell(self, symbol, qty, price):
        self.events.append(("sell", symbol, qty, price))
        return self._replay(symbol)[2][-1]

    def split(self, symbol, ratio):
        self.events.append(("split", symbol, ratio, 0))

    def averageCost(self, symbol):
        held, cost, _ = self._replay(symbol)
        return nearest(Fraction(cost, held)) if held else None

    def openCost(self, symbol):
        return self._replay(symbol)[1]

    def realised(self):
        return sum(sum(self._replay(s)[2]) for s in {e[1] for e in self.events})
