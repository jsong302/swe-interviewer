class TradeFeed:
    def __init__(self, log):
        self.log = log
        self.last = {}  # symbol -> last price in cents
        self.volume = {}  # symbol -> shares traded
        self.bad = 0
        self.rest = ""

    def on_piece(self, piece):
        lines = (self.rest + piece).split("\n")
        self.rest = lines.pop()  # empty when the piece ends with a whole message
        for line in lines:
            try:
                self.on_message(line)
            except ValueError as e:
                self.bad += 1
                if self.bad <= 10 or self.bad % 10_000 == 0:
                    self.log.write(f"bad message {self.bad}: {e}")

    def on_message(self, line):
        symbol, price, shares = line.split("|")
        whole, _, part = price.removeprefix("-").partition(".")
        cents = int(whole) * 100 + int(part.ljust(2, "0"))
        if price.startswith("-"):
            cents = -cents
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
