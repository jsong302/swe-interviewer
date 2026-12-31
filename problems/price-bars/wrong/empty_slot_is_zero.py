# stage: 3
import heapq


def _joined(a, b):
    """The bar of two stretches of time, where a comes before b. None is a stretch without trades."""
    if a is None or b is None:
        return b if a is None else a
    opening, high_a, low_a, _, volume_a = a
    _, high_b, low_b, close, volume_b = b
    # Comparing here is faster than max() and min(), and this runs many times for each call.
    high = high_a if high_a > high_b else high_b
    low = low_a if low_a < low_b else low_b
    return opening, high, low, close, volume_a + volume_b


class PriceBars:
    def __init__(self, slotLength, slots):
        self._slot_length = slotLength
        self._live = {}  # id -> (slot, size) of every trade that counts
        self._arrived = 0
        # For each slot, four heaps: earliest, latest, highest and lowest trade. A cancelled trade
        # stays in them until it reaches the top. The last two items of an entry are price and id.
        self._ordered = {}
        self._volume = [0] * slots
        # A tree of bars: node i joins nodes 2i and 2i+1, and slot s is at leaves + s. The number of
        # leaves is a power of two, so that node 1 is the bar of the whole day.
        self._leaves = 1 << (slots - 1).bit_length()
        self._tree = [None] * (2 * self._leaves)

    def onTrade(self, id, time, price, size):
        slot = time // self._slot_length
        self._arrived += 1
        entries = (
            (time, self._arrived, price, id),
            (-time, -self._arrived, price, id),
            (-price, price, id),
            (price, price, id),
        )
        for heap, entry in zip(self._ordered.setdefault(slot, ([], [], [], [])), entries):
            heapq.heappush(heap, entry)
        self._live[id] = slot, size
        self._volume[slot] += size
        self._refresh(slot)

    def cancel(self, id):
        if id not in self._live:
            return False
        slot, size = self._live.pop(id)
        self._volume[slot] -= size
        self._refresh(slot)
        return True

    def bar(self, slot):
        return list(self._tree[self._leaves + slot] or ()) if self._volume[slot] else []

    def period(self, first, last):
        before, after = None, None  # the parts found so far, at the two ends of the period
        left, right = first + self._leaves, last + self._leaves + 1
        while left < right:
            if left % 2:
                before = _joined(before, self._tree[left])
                left += 1
            if right % 2:
                right -= 1
                after = _joined(self._tree[right], after)
            left //= 2
            right //= 2
        bar = list(_joined(before, after) or ())
        return bar if bar and bar[4] else []

    def _refresh(self, slot):
        """Works out the bar of this slot and every longer bar that contains it."""
        node = self._leaves + slot
        self._tree[node] = self._bar_from_trades(slot)
        while node > 1:
            node //= 2
            self._tree[node] = _joined(self._tree[2 * node], self._tree[2 * node + 1])

    def _bar_from_trades(self, slot):
        if self._volume[slot] == 0:
            del self._ordered[slot]
            return 0, 0, 0, 0, 0
        for heap in self._ordered[slot]:
            while heap[0][-1] not in self._live:
                heapq.heappop(heap)
        opening, close, high, low = (heap[0][-2] for heap in self._ordered[slot])
        return opening, high, low, close, self._volume[slot]
