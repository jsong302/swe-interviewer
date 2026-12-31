class TradeFeed:
    def __init__(self, log):
        self.log = log
        self.last = {}  # symbol -> last price in cents
        self.volume = {}  # symbol -> shares traded
        self.bad = 0
        self.rest = ""

    def on_piece(self, piece):
        lines = (self.rest + piece).split("\n")
        if lines[-1]:
            self.rest = lines.pop()
        try:
            for line in lines:
                if line:
                    self.on_message(line)
        except ValueError as e:
            self.bad += 1
            self.log.write(f"bad message: {e}")

    def on_message(self, line):
        symbol, price, shares = line.split("|")
        whole, _, part = price.partition(".")
        cents = int(whole) * 100 + int(part.ljust(2, "0"))
        shares = int(shares)
        self.last[symbol] = cents
        self.volume[symbol] = self.volume.get(symbol, 0) + shares


class Log:
    def write(self, text):
        pass


class Harness:
    def __init__(self):
        self.feed = TradeFeed(Log())

    def onPiece(self, piece):
        self.feed.on_piece(piece)

    def last(self, symbol):
        return self.feed.last.get(symbol)

    def volume(self, symbol):
        return self.feed.volume.get(symbol, 0)

    def bad(self):
        return self.feed.bad
