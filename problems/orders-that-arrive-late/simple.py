class MarketReplay:
    """Only writes a log. Each answer looks at one order alone and reads the whole log again."""

    def __init__(self, delay):
        self.delay, self.trades, self.reports = delay, [], []
        self.orders, self.cancels = {}, {}

    def send(self, time, id, side, price, size):
        self.orders[id] = (time + self.delay, side, price, size)

    def cancel(self, time, id):
        self.cancels.setdefault(id, time + self.delay)

    def waiting(self, time, side, price, size):
        self.reports.append((time, side, price, size))

    def trade(self, time, price, size):
        before = {id: self.filled(id) for id in self.orders}
        self.trades.append((time, price, size))
        return sorted(id for id, order in self.orders.items() if before[id] < order[3] == self.filled(id))

    def filled(self, id):
        start, side, price, size = self.orders[id]
        end = self.cancels.get(id, float("inf"))
        seen = [(p, n) for t, p, n in self.trades if start < t <= end]
        if any(p < price if side == "B" else p > price for p, _ in seen):
            return size
        front = [n for t, s, p, n in self.reports if t <= start and (s, p) == (side, price)][-1:]
        return min(size, max(0, sum(n for p, n in seen if p == price) - sum(front)))
