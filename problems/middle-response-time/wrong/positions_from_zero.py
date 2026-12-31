# stage: 3
# Counts positions from 0.
class ResponseTimes:
    _SLOTS = 1 << 17  # the first power of two above the longest time, 100,000

    def __init__(self):
        self._total = 0
        self._counts = [0] * self._SLOTS  # how often each time is in the collection
        # A Fenwick tree over the counts: _sums[i] is the sum of the i & -i counts
        # that end just before time i.
        self._sums = [0] * (self._SLOTS + 1)

    def add(self, time):
        self._change(time, 1)

    def addMany(self, time, count):
        self._change(time, count)

    def remove(self, time):
        if self._counts[time] == 0:
            return False
        self._change(time, -1)
        return True

    def middle(self):
        return self.valueAt((self._total - 1) // 2) if self._total else None

    def valueAt(self, position):
        if not 0 <= position < self._total:
            return None
        position += 1
        sums = self._sums
        time, before = 0, 0  # `before` values are smaller than `time`
        step = self._SLOTS // 2
        while step:
            passed = before + sums[time + step]
            if passed < position:
                time += step
                before = passed
            step //= 2
        return time

    def _change(self, time, by):
        self._total += by
        self._counts[time] += by
        sums, slot = self._sums, time + 1
        while slot <= self._SLOTS:
            sums[slot] += by
            slot += slot & -slot
