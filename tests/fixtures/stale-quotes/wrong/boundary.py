# stage: 1
class StaleQuotes:
    def __init__(self, max_age):
        self.max_age, self.seen = max_age, {}

    def onQuote(self, symbol, time):
        self.seen.pop(symbol, None)
        self.seen[symbol] = time

    def stale(self, now):
        out = []
        for s, t in self.seen.items():
            if now - t < self.max_age:
                break
            out.append(s)
        return out

    def remove(self, symbol):
        return self.seen.pop(symbol, None) is not None
