# stage: 1
class FeedTracker:
    """Treats everything below the highest number seen as a duplicate."""

    def __init__(self):
        self.gaps, self.top = [], 0

    def receive(self, first, last):
        if last <= self.top:
            return 0
        if first > self.top + 1:
            self.gaps.append([self.top + 1, first - 1])
        fresh = last - max(first - 1, self.top)
        self.top = last
        return fresh

    def nextNeeded(self):
        return self.gaps[0][0] if self.gaps else self.top + 1

    def missing(self):
        return self.gaps
