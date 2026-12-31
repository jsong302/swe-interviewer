# stage: 2
# Sorts the different times again whenever somebody asks.
class ResponseTimes:
    def __init__(self):
        self.counts, self.total = {}, 0

    def add(self, time):
        self.addMany(time, 1)

    def addMany(self, time, count):
        self.counts[time] = self.counts.get(time, 0) + count
        self.total += count

    def remove(self, time):
        if not self.counts.get(time):
            return False
        self.counts[time] -= 1
        self.total -= 1
        return True

    def middle(self):
        position = (self.total + 1) // 2
        if position == 0:
            return None
        for time in sorted(self.counts):
            position -= self.counts[time]
            if position <= 0:
                return time
