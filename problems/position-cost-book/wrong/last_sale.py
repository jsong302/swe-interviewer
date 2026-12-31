# stage: 1
class Position:
    def __init__(self):
        self.qty = 0
        self.cost = 0


def divide(amount, by):
    """Division rounded half up, for amounts that are not negative."""
    return (2 * amount + by) // (2 * by)


class PositionBook:
    """Share positions at average cost. Money is in whole cents."""

    def __init__(self, commission):
        self.commission = commission  # hundredths of a cent per share
        self.positions = {}
        self.profit = 0

    def buy(self, symbol, qty, price):
        pos = self.positions.setdefault(symbol, Position())
        pos.qty += qty
        pos.cost += qty * price + self._commission(qty)

    def sell(self, symbol, qty, price):
        pos = self.positions[symbol]
        released = pos.cost if qty == pos.qty else qty * self._unit_cost(pos)
        profit = qty * price - self._commission(qty) - released
        pos.qty -= qty
        pos.cost -= released
        self.profit += profit
        return profit

    def split(self, symbol, ratio):
        pos = self.positions.get(symbol)
        if pos is not None:
            pos.qty *= ratio

    def averageCost(self, symbol):
        pos = self.positions.get(symbol)
        if pos is None or pos.qty == 0:
            return None
        return self._unit_cost(pos)

    def openCost(self, symbol):
        pos = self.positions.get(symbol)
        return pos.cost if pos is not None else 0

    def realised(self):
        return self.profit

    def _unit_cost(self, pos):
        return divide(pos.cost, pos.qty)

    def _commission(self, qty):
        return divide(qty * self.commission, 100)
