class TradeFeed:
    """Keeps every trade, and for each client and symbol the number of the first one not yet sent."""

    def __init__(self):
        self.trades = []
        self.unsent = {}

    def subscribe(self, name, symbol):
        self.unsent.setdefault(name, {}).setdefault(symbol, len(self.trades))

    def unsubscribe(self, name, symbol):
        self.unsent.get(name, {}).pop(symbol, None)

    def onTrade(self, symbol, price, venue, qty):
        self.trades.append((symbol, price, venue, qty))

    def poll(self, name, limit):
        due = []
        for symbol, start in self.unsent.get(name, {}).items():
            numbers = [i for i in range(start, len(self.trades)) if self.trades[i][0] == symbol]
            if numbers:
                due.append((numbers[0], symbol, [self.trades[i] for i in numbers]))
        rows = []
        for _, symbol, trades in sorted(due)[:limit]:
            self.unsent[name][symbol] = len(self.trades)
            venues = {v: sum(t[3] for t in trades if t[2] == v) for v in {t[2] for t in trades}}
            rows.append([symbol, trades[-1][1], sum(t[3] for t in trades), venues])
        return rows
