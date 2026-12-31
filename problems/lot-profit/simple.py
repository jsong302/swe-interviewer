class Position:
    """Keeps one list entry per share, in the order the shares were opened."""

    def __init__(self):
        self.long, self.entries = True, []

    def fill(self, qty, price):
        profit = 0
        for _ in range(abs(qty)):
            if self.entries and self.long != (qty > 0):
                profit += self._earned(self.entries.pop(0), price)
            else:
                self.long = qty > 0
                self.entries.append(price)
        return profit

    def openProfit(self, mark):
        return sum(self._earned(entry, mark) for entry in self.entries)

    def closeWorst(self, qty, price):
        profit = 0
        for _ in range(qty):
            if self.entries:
                bad = max(self.entries) if self.long else min(self.entries)
                self.entries.remove(bad)  # the first match is the oldest
                profit += self._earned(bad, price)
        return profit

    def _earned(self, entry, leave):
        return leave - entry if self.long else entry - leave
