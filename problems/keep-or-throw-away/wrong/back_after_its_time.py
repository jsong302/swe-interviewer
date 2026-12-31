# stage: 3
import heapq
import math
from collections import defaultdict


class KeyStore:
    def __init__(self):
        self._now = 0
        self._entries = {}  # key -> (value, until) of every key that exists
        self._holders = defaultdict(int)  # value -> how many keys hold it
        self._ends = []  # heap of (until, key), some of them replaced since
        self._log = []  # (key, its entry before) for every change inside a transaction
        self._marks = []  # length of the log at the start of each open transaction

    def set(self, key, value):
        self._change(key, (value, math.inf))

    def get(self, key):
        entry = self._entries.get(key)
        return entry[0] if entry else None

    def remove(self, key):
        if key not in self._entries:
            return False
        self._change(key, None)
        return True

    def begin(self):
        self._marks.append(len(self._log))

    def commit(self):
        if not self._marks:
            return False
        self._marks.pop()
        if not self._marks:
            self._log.clear()
        return True

    def rollback(self):
        if not self._marks:
            return False
        mark = self._marks.pop()
        while len(self._log) > mark:
            key, before = self._log.pop()
            self._put(key, None)
            if before:
                self._entries[key] = before
                self._holders[before[0]] += 1
        return True

    def count(self, value):
        return self._holders.get(value, 0)

    def setUntil(self, key, value, until):
        self._change(key, (value, until))
        if until > self._now:
            heapq.heappush(self._ends, (until, key))

    def advance(self, now):
        self._now = now
        while self._ends and self._ends[0][0] <= now:
            _, key = heapq.heappop(self._ends)
            entry = self._entries.get(key)
            if entry and entry[1] <= now:
                self._put(key, None)

    def _change(self, key, entry):
        if self._marks:
            self._log.append((key, self._entries.get(key)))
        self._put(key, entry)

    def _put(self, key, entry):
        """The only place that writes an entry. None, or an entry whose time is over, leaves no key."""
        old = self._entries.pop(key, None)
        if old:
            self._holders[old[0]] -= 1
            if self._holders[old[0]] == 0:
                del self._holders[old[0]]
        if entry and entry[1] > self._now:
            self._entries[key] = entry
            self._holders[entry[0]] += 1
