# stage: 2
# Keeps the keys in a list in order of use, and searches the list at every use.
import heapq


class ResultStore:
    def __init__(self, limit):
        self.limit, self.now = limit, 0
        self.entries, self.order, self.ends = {}, [], []

    def _remove(self, key):
        if key in self.entries:
            del self.entries[key]
            self.order.remove(key)

    def get(self, key):
        if key not in self.entries:
            return -1
        self.order.remove(key)
        self.order.append(key)
        return self.entries[key][0]

    def put(self, key, value):
        self.putUntil(key, value, float("inf"))

    def putUntil(self, key, value, until):
        self._remove(key)
        if until <= self.now:
            return
        if len(self.entries) == self.limit:
            self._remove(self.order[0])
        self.entries[key] = (value, until)
        self.order.append(key)
        heapq.heappush(self.ends, (until, key))

    def setTime(self, now):
        self.now = now
        while self.ends and self.ends[0][0] <= now:
            key = heapq.heappop(self.ends)[1]
            if key in self.entries and self.entries[key][1] <= now:
                self._remove(key)

    def used(self):
        return len(self.entries)
