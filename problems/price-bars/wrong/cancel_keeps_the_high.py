# stage: 2
class PriceBars:
    """Keeps the trades in a list by time and reads the answer from the ones inside the period."""

    def __init__(self, slotLength, slots):
        self.length, self.trades, self.seen = slotLength, [], []

    def onTrade(self, id, time, price, size):
        place = len(self.trades)
        while place and self.trades[place - 1][1] > time:
            place -= 1
        self.trades.insert(place, (id, time, price, size))
        self.seen.append((id, time, price, size))

    def cancel(self, id):
        before = len(self.trades)
        self.trades = [t for t in self.trades if t[0] != id]
        return len(self.trades) < before

    def bar(self, slot):
        return self.period(slot, slot)

    def period(self, first, last):
        inside = [t for t in self.trades if first * self.length <= t[1] < (last + 1) * self.length]
        prices = [t[2] for t in inside]
        seen = [t[2] for t in self.seen if first * self.length <= t[1] < (last + 1) * self.length]
        return [prices[0], max(seen), min(seen), prices[-1], sum(t[3] for t in inside)] if inside else []
