# stage: 2
class Timers:
    def __init__(self):
        self.clock, self.count, self.timers = 0, 0, {}

    def start(self, strategy, name, delay):
        self.count += 1
        self.timers[strategy, name] = (self.clock + delay, self.count)

    def cancel(self, strategy, name):
        return self.timers.pop((strategy, name), None) is not None

    def advance(self, now):
        self.clock = now
        due = sorted((when, key) for key, when in self.timers.items() if when[0] <= now)
        for _, key in due:
            del self.timers[key]
        return ["/".join(key) for _, key in due]
