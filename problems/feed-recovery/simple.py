class FeedHandler:
    """Remembers everything received and works out the answer from the start each time."""

    def __init__(self):
        self.updates, self.snapshots, self.count, self.was_live = {}, {0: {}}, 0, True

    def _state(self):
        done = max(self.snapshots)
        held = dict(self.snapshots[done])
        while done + 1 in self.updates:
            done += 1
            symbol, change = self.updates[done]
            held[symbol] = held.get(symbol, 0) + change
        return done, held, all(n <= done for n in self.updates)

    def _note(self):
        live = self._state()[2]
        self.count += self.was_live and not live
        self.was_live = live

    def onUpdate(self, number, symbol, change):
        self.updates[number] = (symbol, change)
        self._note()

    def onSnapshot(self, number, quantities):
        self.snapshots[number] = quantities
        self._note()

    def isLive(self):
        return self._state()[2]

    def quantity(self, symbol):
        _, held, live = self._state()
        return held.get(symbol, 0) if live else None

    def lastApplied(self):
        return self._state()[0]

    def gaps(self):
        return self.count
