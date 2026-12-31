# stage: 3
from heapq import heapify, heappop, heappush


class Timers:
    """One heap for everybody; a pause takes the strategy's timers out and a resume puts them back."""

    def __init__(self):
        self.clock, self.count = 0, 0
        self.live, self.heap, self.paused = {}, [], set()

    def start(self, strategy, name, delay):
        self.count += 1
        due = delay if strategy in self.paused else self.clock + delay
        self.live.setdefault(strategy, {})[name] = (due, self.count)
        if strategy not in self.paused:
            heappush(self.heap, (due, self.count, strategy, name))

    def cancel(self, strategy, name):
        return self.live.get(strategy, {}).pop(name, None) is not None

    def pause(self, strategy):
        if strategy not in self.paused:
            self.paused.add(strategy)
            self._shift(strategy, -self.clock)

    def resume(self, strategy):
        if strategy in self.paused:
            self.paused.discard(strategy)
            self._shift(strategy, self.clock)

    def _shift(self, strategy, by):
        mine = self.live.setdefault(strategy, {})
        for name, (due, number) in mine.items():
            mine[name] = (due + by, number)
        self.heap = [e for e in self.heap if e[2] != strategy]
        if by >= 0 and strategy not in self.paused:
            self.heap += [(due, number, strategy, name) for name, (due, number) in mine.items()]
        heapify(self.heap)

    def advance(self, now):
        self.clock = now
        fired = []
        while self.heap and self.heap[0][0] <= now:
            due, number, strategy, name = heappop(self.heap)
            if self.live[strategy].get(name) == (due, number):
                del self.live[strategy][name]
                fired.append(f"{strategy}/{name}")
        return fired
