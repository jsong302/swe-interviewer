class Timers:
    """Counts down the time each timer has left, instead of storing when it is due."""

    def __init__(self):
        self.clock, self.count, self.timers, self.paused = 0, 0, [], set()

    def start(self, strategy, name, delay):
        self.cancel(strategy, name)
        self.count += 1
        self.timers.append({"owner": strategy, "name": name, "left": delay, "number": self.count})

    def cancel(self, strategy, name):
        before = len(self.timers)
        self.timers = [t for t in self.timers if (t["owner"], t["name"]) != (strategy, name)]
        return len(self.timers) < before

    def pause(self, strategy):
        self.paused.add(strategy)

    def resume(self, strategy):
        self.paused.discard(strategy)

    def advance(self, now):
        passed, self.clock = now - self.clock, now
        running = [t for t in self.timers if t["owner"] not in self.paused]
        for t in running:
            t["left"] -= passed
        due = sorted((t for t in running if t["left"] <= 0), key=lambda t: (t["left"], t["number"]))
        self.timers = [t for t in self.timers if t not in due]
        return [f"{t['owner']}/{t['name']}" for t in due]
