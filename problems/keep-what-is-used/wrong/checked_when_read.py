# stage: 2
# Notices that a result has ended only when somebody asks for it. Until then it takes up room.
from collections import OrderedDict


class ResultStore:
    def __init__(self, limit):
        self.limit, self.now = limit, 0
        self.entries = OrderedDict()

    def get(self, key):
        if key in self.entries and self.entries[key][1] <= self.now:
            del self.entries[key]
        if key not in self.entries:
            return -1
        self.entries.move_to_end(key)
        return self.entries[key][0]

    def put(self, key, value):
        self.putUntil(key, value, float("inf"))

    def putUntil(self, key, value, until):
        self.entries.pop(key, None)
        if until <= self.now:
            return
        if len(self.entries) == self.limit:
            self.entries.popitem(last=False)
        self.entries[key] = (value, until)

    def setTime(self, now):
        self.now = now

    def used(self):
        return sum(until > self.now for _, until in self.entries.values())
