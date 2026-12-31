# stage: 2
class StaleQuotes:
    def __init__(self, max_age):
        self.max_age, self.log, self.n = max_age, {}, 0

    def onQuote(self, symbol, time):
        self.n += 1
        self.log[symbol] = (time, self.n)

    def stale(self, now):
        old = [(t, n, s) for s, (t, n) in self.log.items() if now - t > self.max_age]
        return [s for _, _, s in sorted(old)]

    def remove(self, symbol):
        return self.log.pop(symbol, None) is not None
