class ResultStore:
    """Writes down everything that happened, and searches all of it each time."""

    def __init__(self, limit):
        self.limit, self.now, self.step = limit, 0, 0
        self.rows = []  # [key, value, size, until, step of the last use]

    def _present(self):
        return [r for r in self.rows if r[3] is None or r[3] > self.now]

    def _next(self):
        self.step += 1
        return self.step

    def get(self, key):
        for r in self._present():
            if r[0] == key:
                r[4] = self._next()
                return r[1]
        return -1

    def put(self, key, value):
        self.putSized(key, value, 1, None)

    def putUntil(self, key, value, until):
        self.putSized(key, value, 1, until)

    def putSized(self, key, value, size, until):
        others = [r for r in self._present() if r[0] != key]
        self.rows = others
        if size > self.limit or until is not None and until <= self.now:
            return []
        others = sorted(others, key=lambda r: r[4])
        gone = 0
        while sum(r[2] for r in others[gone:]) + size > self.limit:
            gone += 1
        self.rows = [*others[gone:], [key, value, size, until, self._next()]]
        return [r[0] for r in others[:gone]]

    def setTime(self, now):
        self.now = now

    def used(self):
        return sum(r[2] for r in self._present())
