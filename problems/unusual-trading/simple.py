class TradeWindow:
    """Keeps every trade of the day and looks through all of them for each answer."""

    def __init__(self, length, max_volume, max_range):
        self.length, self.max_volume, self.max_range = length, max_volume, max_range
        self.day = []

    def onTrade(self, id, time, price, qty):
        self.day.append((id, time, price, qty))

    def cancel(self, id, now):
        before = len(self.day)
        self.day = [t for t in self.day if t[0] != id or now - t[1] >= self.length]
        return len(self.day) < before

    def volume(self, now):
        return sum(t[3] for t in self._inside(now))

    def high(self, now):
        return max((t[2] for t in self._inside(now)), default=None)

    def low(self, now):
        return min((t[2] for t in self._inside(now)), default=None)

    def alerts(self, now):
        prices = [t[2] for t in self._inside(now)]
        wide = bool(prices) and max(prices) - min(prices) > self.max_range
        return ["volume"] * (self.volume(now) > self.max_volume) + ["range"] * wide

    def _inside(self, now):
        return [t for t in self.day if now - t[1] < self.length]
