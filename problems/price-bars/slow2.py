# stage: 3
import heapq


class PriceBars:
    """Keeps the bar of every slot ready, and goes through the slots of a period."""

    def __init__(self, slotLength, slots):
        self.length, self.live, self.arrived = slotLength, {}, 0
        self.heaps, self.volume = {}, [0] * slots

    def onTrade(self, id, time, price, size):
        slot = time // self.length
        self.arrived += 1
        entries = (time, self.arrived), (-time, -self.arrived), (-price,), (price,)
        for heap, entry in zip(self.heaps.setdefault(slot, ([], [], [], [])), entries):
            heapq.heappush(heap, (*entry, price, id))
        self.live[id] = slot, size
        self.volume[slot] += size

    def cancel(self, id):
        if id not in self.live:
            return False
        slot, size = self.live.pop(id)
        self.volume[slot] -= size
        return True

    def bar(self, slot):
        if not self.volume[slot]:
            return []
        for heap in self.heaps[slot]:
            while heap[0][-1] not in self.live:
                heapq.heappop(heap)
        opening, close, high, low = (heap[0][-2] for heap in self.heaps[slot])
        return [opening, high, low, close, self.volume[slot]]

    def period(self, first, last):
        bars = [bar for bar in map(self.bar, range(first, last + 1)) if bar]
        if not bars:
            return []
        return [bars[0][0], max(b[1] for b in bars), min(b[2] for b in bars), bars[-1][3], sum(b[4] for b in bars)]
