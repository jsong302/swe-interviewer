# stage: 1
class Timers:
    def __init__(self):
        self.clock, self.due = 0, {}

    def start(self, strategy, name, delay):
        self.due[strategy, name] = self.clock + delay

    def advance(self, now):
        self.clock = now
        ready = sorted((due, key) for key, due in self.due.items() if due <= now)
        for _, key in ready:
            del self.due[key]
        return ["/".join(key) for _, key in ready]
