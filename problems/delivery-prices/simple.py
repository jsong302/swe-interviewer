class Shop:
    """Keeps the whole history of requests and works everything out from it."""

    def __init__(self, attempts, first_wait, max_failures, pause, outages):
        self.attempts, self.first_wait = attempts, first_wait
        self.max_failures, self.pause, self.outages = max_failures, pause, outages
        self.end = 0
        self.history = []  # (time, whether the service answered)

    def price(self, at, grams):
        start = max(self.end, at)
        for n in range(self.attempts):
            self.end = start + self.first_wait * (2**n - 1)
            if self._resting(self.end):
                continue
            up = not any(a <= self.end < b for a, b in self.outages)
            self.history.append((self.end, up))
            if up:
                return -1 if grams > 20_000 else 300 + grams // 10
        return None

    def asked(self):
        return [time for time, _ in self.history]

    def _resting(self, now):
        last = self.history[-self.max_failures :]
        if len(last) < self.max_failures or any(up for _, up in last):
            return False
        return now < last[-1][0] + self.pause
