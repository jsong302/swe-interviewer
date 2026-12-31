from itertools import combinations


class PriceHistory:
    """Compares every pair of trades in the range."""

    def __init__(self):
        self.trades = {}  # keeps arrival order

    def onTrade(self, id, second, price):
        self.trades[id] = (second, price)

    def worstFall(self, start, end):
        prices = [p for second, p in self.trades.values() if start <= second <= end]
        return max([0, *(a - b for a, b in combinations(prices, 2))])

    def correct(self, id, price):
        if id in self.trades:
            self.trades[id] = (self.trades[id][0], price)
            return True
        return False

    def cancel(self, id):
        return self.trades.pop(id, None) is not None
