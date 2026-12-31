# stage: 2
from bisect import bisect_left, bisect_right


class _Runs:
    """A set of message numbers, kept as sorted runs that never touch each other."""

    def __init__(self, firsts=(), lasts=()):
        self.firsts = list(firsts)
        self.lasts = list(lasts)

    def add(self, first, last):
        """Adds first..last and returns how many of them were not there yet."""
        lo = bisect_left(self.lasts, first - 1)  # runs lo..hi-1 overlap or touch the new one
        hi = bisect_right(self.firsts, last + 1)
        fresh = last - first + 1
        for k in range(lo, min(lo + 1, hi)):
            fresh -= max(0, min(last, self.lasts[k]) - max(first, self.firsts[k]) + 1)
        if lo < hi:
            first = min(first, self.firsts[lo])
            last = max(last, self.lasts[hi - 1])
        self.firsts[lo:hi] = [first]
        self.lasts[lo:hi] = [last]
        return fresh

    def first_absent(self):
        return self.lasts[0] + 1 if self.firsts and self.firsts[0] == 1 else 1

    def first_gap(self):
        """The lowest gap that has a run after it, or None."""
        start = self.first_absent()
        after = 0 if start == 1 else 1
        return (start, self.firsts[after] - 1) if after < len(self.firsts) else None

    def gaps(self):
        starts = [1] + [last + 1 for last in self.lasts]
        return [[start, first - 1] for start, first in zip(starts, self.firsts) if start < first]

    def copy(self):
        return _Runs(self.firsts, self.lasts)


class FeedTracker:
    def __init__(self):
        self._received = _Runs()
        self._handled = _Runs()  # received, or already asked for

    def receive(self, first, last):
        self._handled.add(first, last)
        return self._received.add(first, last)

    def nextNeeded(self):
        return self._received.first_absent()

    def missing(self):
        return self._received.gaps()

    def request(self, max_count):
        ranges = []
        while max_count > 0 and (gap := self._handled.first_gap()):
            first, last = gap
            last = min(last, first + max_count - 1)
            self._handled.add(first, last)
            ranges.append([first, last])
            max_count -= last - first + 1
        return ranges

    def replayLost(self):
        self._handled = self._received.copy()
