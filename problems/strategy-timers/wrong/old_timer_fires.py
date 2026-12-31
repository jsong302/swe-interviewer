# stage: 1
from heapq import heappop, heappush


class Timers:
    def __init__(self):
        self.clock, self.count, self.heap, self.live = 0, 0, [], set()

    def start(self, strategy, name, delay):
        self.count += 1
        self.live.add((strategy, name))
        heappush(self.heap, (self.clock + delay, self.count, strategy, name))

    def cancel(self, strategy, name):
        known = (strategy, name) in self.live
        self.live.discard((strategy, name))
        return known

    def advance(self, now):
        self.clock, fired = now, []
        while self.heap and self.heap[0][0] <= now:
            _, _, strategy, name = heappop(self.heap)
            if (strategy, name) in self.live:
                self.live.discard((strategy, name))
                fired.append(f"{strategy}/{name}")
        return fired
