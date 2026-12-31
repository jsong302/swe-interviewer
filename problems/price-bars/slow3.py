# stage: 2
class PriceBars:
    """Keeps the four special trades of each slot, and looks through the slot when one of them is cancelled."""

    BEST = (min, 0), (max, 1), (min, 1), (max, 0)  # open, high, low, close; 0 is by time, 1 is by price

    def __init__(self, slotLength, slots):
        self.length, self.slot_of, self.arrived = slotLength, {}, 0
        self.trades = [{} for _ in range(slots)]  # id -> ((time, order), (price, order), size)
        self.ends = [[] for _ in range(slots)]
        self.volume = [0] * slots

    def onTrade(self, id, time, price, size):
        slot = self.slot_of[id] = time // self.length
        self.arrived += 1
        trade = self.trades[slot][id] = (time, self.arrived), (price, self.arrived), size
        old = self.ends[slot] or [trade] * 4
        self.ends[slot] = [best(end, trade, key=lambda t: t[k]) for end, (best, k) in zip(old, self.BEST)]
        self.volume[slot] += size

    def cancel(self, id):
        slot = self.slot_of.pop(id, None)
        if slot is None:
            return False
        trades = self.trades[slot]
        gone = trades.pop(id)
        self.volume[slot] -= gone[2]
        if not trades:
            self.ends[slot] = []
        for i, (best, k) in enumerate(self.BEST if trades else ()):
            if self.ends[slot][i] is gone:
                self.ends[slot][i] = best(trades.values(), key=lambda t: t[k])
        return True

    def bar(self, slot):
        return [end[1][0] for end in self.ends[slot]] + [self.volume[slot]] if self.trades[slot] else []
