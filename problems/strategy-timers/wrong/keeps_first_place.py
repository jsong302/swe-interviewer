# stage: 1
class Timers:
    def __init__(self):
        self.clock, self.due = 0, {}

    def start(self, strategy, name, delay):
        self.due[strategy, name] = self.clock + delay

    def advance(self, now):
        self.clock = now
        ready = sorted(((k, due) for k, due in self.due.items() if due <= now), key=lambda x: x[1])
        for key, _ in ready:
            del self.due[key]
        return ["/".join(key) for key, _ in ready]
