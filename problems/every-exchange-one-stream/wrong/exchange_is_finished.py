# stage: 1
# Waits no longer for an exchange that has reached the highest number in the limits.
from heapq import heappop, heappush


class Exchange:
    """What has arrived from one exchange, and the earliest message that it could still deliver."""

    def __init__(self, index):
        self.index = index
        self.delivered = [0, 0]  # the highest number from each line
        self.early = {}  # number -> sent, for messages that arrived after a missing one
        self.missing = 1  # the lowest number that can still arrive
        self.latest = 0  # the latest `sent` that arrived below `missing`, or 0 if none did

    def receive(self, line, number, sent):
        """Returns whether the message is new."""
        self.delivered[line] = number
        is_new = number >= self.missing and number not in self.early
        if is_new:
            self.early[number] = sent
        while self.missing in self.early or self.missing <= min(self.delivered):  # arrived or lost
            self.latest = self.early.pop(self.missing, self.latest)
            self.missing += 1
        return is_new

    def earliest_to_come(self):
        if self.missing > 200_000:
            return float("inf"), self.index, self.missing
        return self.latest, self.index, self.missing


def merge(exchanges, arrivals):
    sources = [Exchange(index) for index in range(exchanges)]
    to_come = [source.earliest_to_come() for source in sources]
    waiting = []  # heap of (sent, exchange, number), which is the time order
    stream = []
    for step, (exchange, line, number, sent) in enumerate(arrivals):
        source = sources[exchange]
        if source.receive(line, number, sent):
            heappush(waiting, (sent, exchange, number))
        to_come[exchange] = source.earliest_to_come()

        is_last = step == len(arrivals) - 1
        limit = min(to_come)
        while waiting and (is_last or waiting[0] < limit):
            _, origin, passed = heappop(waiting)
            stream.append([origin, passed, step])
    return stream
