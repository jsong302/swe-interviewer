# stage: 2
from bisect import bisect_left, bisect_right


class PriceHistory:
    def __init__(self):
        self.seconds, self.prices = [], []

    def onTrade(self, id, second, price):
        self.seconds.append(second)
        self.prices.append(price)

    def worstFall(self, start, end):
        high = worst = 0
        for i in range(bisect_left(self.seconds, start), bisect_right(self.seconds, end)):
            price = self.prices[i]
            if price > high:
                high = price
            elif high - price > worst:
                worst = high - price
        return worst
