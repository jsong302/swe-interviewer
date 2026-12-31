# stage: 3
from bisect import bisect_left


class _Window:
    """Accepted value over the last `length` ms, held against one limit."""

    def __init__(self, length, limit):
        self._length = length
        self._limit = limit
        self._times = []  # when each order was accepted, oldest first
        self._totals = []  # everything accepted so far, up to and including that order
        self._first = 0  # index of the oldest order that still counts
        self._expired = 0  # total value of the orders that no longer count

    def add(self, now, value):
        self._times.append(now)
        self._totals.append(self._total() + value)

    def earliest(self, now, value):
        """The first time from `now` on when `value` fits. It must not exceed the limit itself."""
        self._expire(now)
        must_expire = self._total() + value - self._limit
        if must_expire <= self._expired:
            return now
        last_to_go = bisect_left(self._totals, must_expire, self._first)
        return self._times[last_to_go] + self._length

    def _total(self):
        return self._totals[-1] if self._totals else self._expired

    def _expire(self, now):
        while self._first < len(self._times) and self._times[self._first] + self._length <= now:
            self._expired = self._totals[self._first]
            self._first += 1
        if self._first > 1000 and self._first * 2 > len(self._times):  # drop the dead half now and then
            del self._times[: self._first], self._totals[: self._first]
            self._first = 0


class OrderGate:
    def __init__(self, window, trader_limit, firm_limit):
        self._window = window
        self._trader_limit = trader_limit
        self._largest = min(trader_limit, firm_limit)
        self._firm = _Window(window, firm_limit)
        self._traders = {}

    def submit(self, time, trader, value):
        if value > self._largest or max(self._firm.earliest(time, value), self._trader(trader).earliest(time, value)) != time:
            return False
        self._firm.add(time, value)
        self._trader(trader).add(time, value)
        return True

    def earliest(self, time, trader, value):
        if value > self._largest:
            return -1
        return self._trader(trader).earliest(time, value)

    def _trader(self, name):
        if name not in self._traders:
            self._traders[name] = _Window(self._window, self._trader_limit)
        return self._traders[name]
