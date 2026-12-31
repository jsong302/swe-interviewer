# stage: 3
# Makes room first, and takes the old result of the key away only then.
import heapq
from collections import OrderedDict
from typing import NamedTuple

NEVER = float("inf")


class Entry(NamedTuple):
    value: int
    size: int
    until: float


class ResultStore:
    def __init__(self, limit):
        self._limit = limit
        self._used = 0
        self._now = 0
        self._entries = OrderedDict()  # key -> Entry, the one unused for longest first
        self._ends = []  # heap of (until, key); some may be left from an older entry of the key

    def get(self, key):
        entry = self._entries.get(key)
        if entry is None:
            return -1
        self._entries.move_to_end(key)
        return entry.value

    def put(self, key, value):
        self.putSized(key, value, 1, NEVER)

    def putUntil(self, key, value, until):
        self.putSized(key, value, 1, until)

    def putSized(self, key, value, size, until):
        forgotten = []
        if until <= self._now or size > self._limit:
            self._remove(key)
            return forgotten
        while self._used + size > self._limit:
            oldest = next(iter(self._entries))
            self._remove(oldest)
            forgotten.append(oldest)
        self._remove(key)
        self._entries[key] = Entry(value, size, until)
        self._used += size
        if until < NEVER:
            self._add_end(until, key)
        return forgotten

    def setTime(self, now):
        self._now = now
        while self._ends and self._ends[0][0] <= now:
            _, key = heapq.heappop(self._ends)
            entry = self._entries.get(key)
            if entry is not None and entry.until <= now:
                self._remove(key)

    def used(self):
        return self._used

    def _remove(self, key):
        entry = self._entries.pop(key, None)
        if entry is not None:
            self._used -= entry.size

    def _add_end(self, until, key):
        heapq.heappush(self._ends, (until, key))
        if len(self._ends) > 2 * len(self._entries):  # mostly left over, so start again
            self._ends = [(entry.until, key) for key, entry in self._entries.items() if entry.until < NEVER]
            heapq.heapify(self._ends)
