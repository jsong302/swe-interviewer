"""Keeps every message and every text there ever was, and works out each answer from them."""


class PriceBoard:
    def __init__(self):
        self.symbols, self.channel_of, self.log, self.missing = [], {}, {}, {}
        self.base = {}  # symbol -> (number, bids, asks) of the last snapshot used
        self.unsure = set()
        self.now, self.history = 0, {}  # symbol -> [(step, text)]
        self.watched = {}  # screen -> symbol -> [step of the last text sent or of watching, last text sent]

    def step(self):
        self.now += 1
        for s in self.symbols:
            text = self.quote(s)
            if not self.history[s] or self.history[s][-1][1] != text:
                self.history[s].append((self.now, text))

    def addSymbol(self, channel, symbol):
        self.symbols.append(symbol)
        self.channel_of[symbol] = channel
        self.log.setdefault(channel, [])
        self.missing.setdefault(channel, 0)
        self.base[symbol], self.history[symbol] = (0, [], []), []
        self.step()

    def receive(self, channel, number, *what):
        last = self.log[channel][-1][0] if self.log[channel] else 0
        if number > last:
            if number != last + 1:
                self.missing[channel] = number - 1
                self.unsure |= {s for s in self.symbols if self.channel_of[s] == channel}
            self.log[channel].append((number, *what))
        self.step()

    def update(self, channel, number, symbol, side, price, size):
        self.receive(channel, number, symbol, side, price, size)

    def clear(self, channel, number):
        self.receive(channel, number, None, None, None, None)

    def snapshot(self, symbol, number, bids, asks):
        used = symbol in self.unsure and number >= self.missing[self.channel_of[symbol]]
        if used:
            self.unsure.remove(symbol)
            self.base[symbol] = (number, bids, asks)
        self.step()
        return used

    def quote(self, symbol):
        if symbol in self.unsure:
            return symbol + " UNSURE"
        start, bids, asks = self.base[symbol]
        book = {"BID": dict(map(tuple, bids)), "ASK": dict(map(tuple, asks))}
        for number, about, side, price, size in self.log[self.channel_of[symbol]]:
            if number <= start:
                continue
            if about is None:
                book = {"BID": {}, "ASK": {}}
            elif about == symbol:
                book[side][price] = size
        out = [symbol]
        for side, pick in (("BID", max), ("ASK", min)):
            prices = [p for p, q in book[side].items() if q]
            out.append(f"{book[side][pick(prices)]}@{pick(prices)}" if prices else "-")
        return " ".join(out)

    def watch(self, screen, symbol):
        self.step()
        mine = self.watched.setdefault(screen, {})
        if symbol in mine:
            return False
        mine[symbol] = [self.now, None]
        return True

    def unwatch(self, screen, symbol):
        self.step()
        return self.watched.get(screen, {}).pop(symbol, None) is not None

    def waiting_since(self, symbol, since, sent):
        """The step of the first text in the unbroken run, up to now, of texts that differ from the one sent."""
        if sent is None:
            return since
        first = None
        for step, text in self.history[symbol]:
            if step > since:
                first = None if text == sent else first or step
        return first

    def poll(self, screen, count):
        self.step()
        mine, rows = self.watched.get(screen, {}), []
        for symbol, (since, sent) in mine.items():
            first = self.waiting_since(symbol, since, sent)
            if first:
                rows.append((first, self.symbols.index(symbol), symbol))
        out = []
        for _, _, symbol in sorted(rows)[:count]:
            out.append(self.quote(symbol))
            mine[symbol] = [self.now, out[-1]]
        return out
