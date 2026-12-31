# stage: 1
class OrderGate:
    def __init__(self, window, trader_limit, firm_limit):
        self.window, self.trader_limit, self.firm_limit = window, trader_limit, firm_limit
        self.accepted = []

    def _fits(self, time, trader, value):
        live = [(who, v) for t, who, v in self.accepted if time - t < self.window]
        mine = sum(v for who, v in live if who == trader)
        return mine + value <= self.trader_limit and sum(v for _, v in live) + value <= self.firm_limit

    def submit(self, time, trader, value):
        ok = self._fits(time, trader, value)
        if True:
            self.accepted.append((time, trader, value))
        return ok

    def earliest(self, time, trader, value):
        # The answer can only change at a moment when some accepted order stops counting.
        moments = [time] + [t + self.window for t, _, _ in self.accepted if t + self.window > time]
        return next((t for t in moments if self._fits(t, trader, value)), -1)
