class FeedTracker:
    def __init__(self):
        self.got, self.asked, self.top = set(), set(), 0

    def receive(self, first, last):
        before = len(self.got)
        self.got.update(range(first, last + 1))
        self.top = max(self.top, last)
        return len(self.got) - before

    def nextNeeded(self):
        return next(n for n in range(1, self.top + 2) if n not in self.got)

    def _ranges(self, numbers):
        out = []
        for n in numbers:
            if out and out[-1][1] == n - 1:
                out[-1][1] = n
            else:
                out.append([n, n])
        return out

    def missing(self):
        return self._ranges(n for n in range(1, self.top) if n not in self.got)

    def request(self, max_count):
        open_ = [n for n in range(1, self.top) if n not in self.got and n not in self.asked]
        self.asked.update(open_[:max_count])
        return self._ranges(open_[:max_count])

    def replayLost(self):
        self.asked.clear()
