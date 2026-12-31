# stage: 1
class PriceBars:
    def __init__(self, slotLength, slots):
        self.length = slotLength
        self.bars = [[] for _ in range(slots)]

    def onTrade(self, id, time, price, size):
        bar = self.bars[time // self.length]
        if not bar:
            bar.extend([price, 0, 0, price, 0])
        bar[1] = max(bar[1], price)
        bar[2] = min(bar[2], price)
        bar[3] = price
        bar[4] += size

    def bar(self, slot):
        return list(self.bars[slot])
