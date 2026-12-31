# stage: 2
# Looks at every result for its end each time the clock moves.
from collections import OrderedDict


class ResultStore:
    def __init__(self, limit):
        self.limit, self.now = limit, 0
        self.entries = OrderedDict()

    def get(self, key):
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
        for key in [k for k, (_, until) in self.entries.items() if until <= now]:
            del self.entries[key]

    def used(self):
        return len(self.entries)
