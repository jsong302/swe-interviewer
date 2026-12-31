# stage: 3
# Uses a plain dict in order of use. Finding its first key gets slower with every key that was removed before it.
import heapq


class ResultStore:
    def __init__(self, limit):
        self.limit, self.now, self.units = limit, 0, 0
        self.entries, self.ends = {}, []

    def get(self, key):
        if key not in self.entries:
            return -1
        entry = self.entries[key] = self.entries.pop(key)
        return entry[0]

    def put(self, key, value):
        self.putSized(key, value, 1, float("inf"))

    def putUntil(self, key, value, until):
        self.putSized(key, value, 1, until)

    def putSized(self, key, value, size, until):
        self._remove(key)
        forgotten = []
        if until <= self.now or size > self.limit:
            return forgotten
        while self.units + size > self.limit:
            oldest = next(iter(self.entries))
            self._remove(oldest)
            forgotten.append(oldest)
        self.entries[key] = (value, size, until)
        self.units += size
        heapq.heappush(self.ends, (until, key))
        return forgotten

    def setTime(self, now):
        self.now = now
        while self.ends and self.ends[0][0] <= now:
            key = heapq.heappop(self.ends)[1]
            if key in self.entries and self.entries[key][2] <= now:
                self._remove(key)

    def used(self):
        return self.units

    def _remove(self, key):
        if key in self.entries:
            self.units -= self.entries.pop(key)[1]
