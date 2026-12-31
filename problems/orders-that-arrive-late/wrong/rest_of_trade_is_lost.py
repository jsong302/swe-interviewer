# stage: 3
from collections import deque


class MarketReplay:
    def __init__(self, delay):
        self.delay = delay
        self.travelling = deque()
        self.orders = {}  # id -> [side, price, others in front, size left, size done]
        self.at = {}  # (side, price) -> ids of our orders there
        self.others = {}

    def send(self, time, id, side, price, size):
        self.orders[id] = [side, price, 0, size, 0]
        self.travelling.append((time + self.delay, id, False))

    def cancel(self, time, id):
        self.travelling.append((time + self.delay, id, True))

    def waiting(self, time, side, price, size):
        self._deliver(time)
        self.others[side, price] = size

    def _deliver(self, time):
        while self.travelling and self.travelling[0][0] < time:
            _, id, stop = self.travelling.popleft()
            order = self.orders[id]
            place = order[0], order[1]
            if stop:
                self.at.get(place, set()).discard(id)
            else:
                order[2] = self.others.get(place, 0)
                self.at.setdefault(place, set()).add(id)

    def trade(self, time, price, size):
        self._deliver(time)
        completed = []
        for side, limit in list(self.at):
            if limit == price:
                for id in self.at[side, limit]:
                    order = self.orders[id]
                    front = min(size, order[2])
                    part = 0 if front else min(size, order[3])
                    order[2] -= front
                    order[3] -= part
                    order[4] += part
                    if order[3] == 0:
                        completed.append(id)
                self.at[side, limit].difference_update(completed)
            elif price < limit if side == "B" else price > limit:
                for id in self.at.pop((side, limit)):
                    self.orders[id][4] += self.orders[id][3]
                    completed.append(id)
        return sorted(completed)

    def filled(self, id):
        return self.orders[id][4]
