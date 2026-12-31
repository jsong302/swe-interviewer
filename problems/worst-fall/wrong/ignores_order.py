# stage: 1
class PriceHistory:
    def __init__(self):
        self.trades = []

    def onTrade(self, trade_id, second, price):
        self.trades.append((second, price))

    def worstFall(self, start, end):
        prices = [p for s, p in self.trades if start <= s <= end]
        return max(prices) - min(prices) if prices else 0
