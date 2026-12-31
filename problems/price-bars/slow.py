# stage: 2
class PriceBars:
    """Keeps the trades of each slot and works out a bar when somebody asks."""

    def __init__(self, slotLength, slots):
        self.length, self.slots, self.slot_of, self.arrived = slotLength, {}, {}, 0

    def onTrade(self, id, time, price, size):
        slot = self.slot_of[id] = time // self.length
        self.arrived += 1
        self.slots.setdefault(slot, {})[id] = (time, self.arrived, price, size)

    def cancel(self, id):
        slot = self.slot_of.pop(id, None)
        if slot is None:
            return False
        del self.slots[slot][id]
        return True

    def bar(self, slot):
        trades = self.slots.get(slot)
        if not trades:
            return []
        trades = trades.values()
        prices = [t[2] for t in trades]
        return [min(trades)[2], max(prices), min(prices), max(trades)[2], sum(t[3] for t in trades)]
