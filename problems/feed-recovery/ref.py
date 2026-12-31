import heapq


class FeedHandler:
    """Keeps the quantity of every symbol from numbered updates, and repairs gaps."""

    def __init__(self):
        self.quantities = {}
        self.applied = 0  # number of the last update included in quantities
        self.recovering = False
        self.early = []  # updates that cannot be applied yet, lowest number first
        self.gap_count = 0

    def onUpdate(self, number, symbol, change):
        if number <= self.applied:
            return
        if not self.recovering:
            if number == self.applied + 1:
                self._apply(number, symbol, change)
                return
            self.recovering = True
            self.gap_count += 1
        heapq.heappush(self.early, (number, symbol, change))
        self._catch_up()

    def onSnapshot(self, number, quantities):
        if number <= self.applied:
            return
        self.quantities = dict(quantities)
        self.applied = number
        self._catch_up()

    def isLive(self):
        return not self.recovering

    def quantity(self, symbol):
        if self.recovering:
            return None
        return self.quantities.get(symbol, 0)

    def lastApplied(self):
        return self.applied

    def gaps(self):
        return self.gap_count

    def _apply(self, number, symbol, change):
        self.quantities[symbol] = self.quantities.get(symbol, 0) + change
        self.applied = number

    def _catch_up(self):
        while self.early and self.early[0][0] <= self.applied + 1:
            update = heapq.heappop(self.early)
            # A repeat, or an update the snapshot already covers, is only thrown away.
            if update[0] == self.applied + 1:
                self._apply(*update)
        if not self.early:
            self.recovering = False
