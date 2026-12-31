# stage: 1
from heapq import heapify, heappop, heappush


class Strategy:
    """One strategy's timers, on a private clock that stops while it is paused."""

    def __init__(self, name):
        self.name = name
        self.behind = 0  # how far the private clock is behind the shared one
        self.paused_at = None  # shared time of the pause, or None while running
        self.live = {}  # timer name -> (private due time, start number)
        self.heap = []  # (private due time, start number, timer name); may hold dead entries
        self.queued = None  # our entry in the shared heap that still counts

    def private_time(self, clock):
        return (clock if self.paused_at is None else self.paused_at) - self.behind

    def add(self, timer, due, number):
        self.live[timer] = (due, number)
        heappush(self.heap, (due, number, timer))
        if len(self.heap) > 2 * len(self.live) + 16:  # mostly dead: rebuild
            self.heap = [(*key, name) for name, key in self.live.items()]
            heapify(self.heap)

    def first(self):
        """The live timer that is due next, or None."""
        while self.heap:
            due, number, timer = self.heap[0]
            if self.live.get(timer) == (due, number):
                return due, number, timer
            heappop(self.heap)
        return None


class Timers:
    def __init__(self):
        self.clock = 0
        self.started = 0
        self.strategies = {}
        self.next_up = []  # (shared due time, start number, strategy name)

    def start(self, strategy, name, delay):
        s = self._strategy(strategy)
        self.started += 1
        s.add(name, s.private_time(self.clock) + delay, self.started)
        self._requeue(s)

    def cancel(self, strategy, name):
        s = self._strategy(strategy)
        found = s.live.pop(name, None) is not None
        self._requeue(s)
        return found

    def pause(self, strategy):
        s = self._strategy(strategy)
        if s.paused_at is None:
            s.paused_at = self.clock
            self._requeue(s)

    def resume(self, strategy):
        s = self._strategy(strategy)
        if s.paused_at is not None:
            s.behind += self.clock - s.paused_at
            s.paused_at = None
            self._requeue(s)

    def advance(self, now):
        self.clock = now
        fired = []
        while self.next_up and self.next_up[0][0] < now:
            entry = heappop(self.next_up)
            s = self.strategies[entry[2]]
            if entry != s.queued:
                continue  # this strategy changed after the entry was made
            _, _, timer = s.first()
            del s.live[timer]
            fired.append(f"{s.name}/{timer}")
            self._requeue(s)
        return fired

    def _strategy(self, name):
        if name not in self.strategies:
            self.strategies[name] = Strategy(name)
        return self.strategies[name]

    def _requeue(self, s):
        """Make the shared heap show this strategy's next timer, if it has one that can fire."""
        first = s.first() if s.paused_at is None else None
        entry = first and (first[0] + s.behind, first[1], s.name)
        if entry != s.queued:
            s.queued = entry
            if len(self.next_up) > 2 * len(self.strategies) + 16:  # mostly dead: rebuild
                self.next_up = [other.queued for other in self.strategies.values() if other.queued]
                heapify(self.next_up)
            elif entry:
                heappush(self.next_up, entry)
