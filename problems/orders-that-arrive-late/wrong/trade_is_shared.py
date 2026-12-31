# stage: 1
from collections import deque


class MarketReplay:
    def __init__(self, delay):
        self.delay = delay
        self.travelling = deque()
        self.live = {}  # id -> [side, price, size left], in the market now
        self.done = {}

    def send(self, time, id, side, price, size):
        self.done[id] = 0
        self.travelling.append((time + self.delay, id, [side, price, size]))

    def cancel(self, time, id):
        self.travelling.append((time + self.delay, id, None))

    def trade(self, time, price, size):
        while self.travelling and self.travelling[0][0] < time:
            _, id, order = self.travelling.popleft()
            if order:
                self.live[id] = order
            else:
                self.live.pop(id, None)
        completed = []
        for id, order in self.live.items():
            side, limit, left = order
            if price == limit:
                part = min(size, left)
                size -= part
            elif price < limit if side == "B" else price > limit:
                part = left
            else:
                continue
            order[2] -= part
            self.done[id] += part
            if order[2] == 0:
                completed.append(id)
        for id in completed:
            del self.live[id]
        return sorted(completed)

    def filled(self, id):
        return self.done[id]
