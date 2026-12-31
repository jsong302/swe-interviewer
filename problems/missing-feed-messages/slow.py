# stage: 2
class FeedTracker:
    """One entry per message."""

    def __init__(self):
        self.got, self.next, self.top = set(), 1, 0

    def receive(self, first, last):
        fresh = [n for n in range(first, last + 1) if n not in self.got]
        self.got.update(fresh)
        while self.next in self.got:
            self.next += 1
        self.top = max(self.top, last)
        return len(fresh)

    def nextNeeded(self):
        return self.next

    def missing(self):
        out = []
        for n in range(self.next, self.top):
            if n not in self.got:
                if out and out[-1][1] == n - 1:
                    out[-1][1] = n
                else:
                    out.append([n, n])
        return out
