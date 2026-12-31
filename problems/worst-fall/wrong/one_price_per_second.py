# stage: 1
class PriceHistory:
    def __init__(self):
        self.last = {}

    def onTrade(self, trade_id, second, price):
        self.last[second] = price

    def worstFall(self, start, end):
        high = worst = 0
        for second, price in self.last.items():
            if start <= second <= end:
                high = max(high, price)
                worst = max(worst, high - price)
        return worst
