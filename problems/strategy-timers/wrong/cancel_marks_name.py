# stage: 2
from heapq import heappop, heappush


class Timers:
    def __init__(self):
        self.clock, self.count, self.heap, self.latest, self.dead = 0, 0, [], {}, set()

    def start(self, strategy, name, delay):
        self.count += 1
        self.latest[strategy, name] = self.count
        heappush(self.heap, (self.clock + delay, self.count, strategy, name))

    def cancel(self, strategy, name):
        key = (strategy, name)
        if key not in self.latest or key in self.dead:
            return False
        self.dead.add(key)
        return True

    def advance(self, now):
        self.clock, fired = now, []
        while self.heap and self.heap[0][0] <= now:
            _, count, strategy, name = heappop(self.heap)
            key = (strategy, name)
            if self.latest.get(key) != count:
                continue
            del self.latest[key]
            if key in self.dead:
                self.dead.discard(key)
            else:
                fired.append(f"{strategy}/{name}")
        return fired
