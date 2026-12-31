# stage: 3
# Keeps the different times in order and remembers where it found the last answer, and walks from there to the next one.
from bisect import bisect_left, insort


class ResponseTimes:
    def __init__(self):
        self.times, self.counts, self.total = [], {}, 0
        self.at = self.below = 0  # a place in self.times, and how many values stand before it

    def add(self, time):
        self.addMany(time, 1)

    def addMany(self, time, count):
        if time not in self.counts:
            place = bisect_left(self.times, time)
            insort(self.times, time)
            self.counts[time] = 0
            if place < self.at:
                self.at += 1
        self.counts[time] += count
        self.total += count
        if self.at < len(self.times) and time < self.times[self.at]:
            self.below += count

    def remove(self, time):
        if not self.counts.get(time):
            return False
        self.addMany(time, -1)
        return True

    def middle(self):
        return self.valueAt((self.total + 1) // 2)

    def valueAt(self, position):
        if not 1 <= position <= self.total:
            return None
        while self.below >= position:
            self.at -= 1
            self.below -= self.counts[self.times[self.at]]
        while self.below + self.counts[self.times[self.at]] < position:
            self.below += self.counts[self.times[self.at]]
            self.at += 1
        return self.times[self.at]
