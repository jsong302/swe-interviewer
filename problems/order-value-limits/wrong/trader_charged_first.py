# stage: 2
from collections import defaultdict, deque


class OrderGate:
    """Charges the trader before looking at the firm's limit."""

    def __init__(self, window, trader_limit, firm_limit):
        self.window, self.trader_limit, self.firm_limit = window, trader_limit, firm_limit
        self.live = defaultdict(deque)
        self.used = defaultdict(int)

    def _take(self, key, limit, time, value):
        live = self.live[key]
        while live and live[0][0] + self.window <= time:
            self.used[key] -= live.popleft()[1]
        if self.used[key] + value > limit:
            return False
        live.append((time, value))
        self.used[key] += value
        return True

    def submit(self, time, trader, value):
        return self._take(trader, self.trader_limit, time, value) and self._take(None, self.firm_limit, time, value)
