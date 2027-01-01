"""Answers every question from a diary of all trades, bars and splits."""


class Simulator:
    def __init__(self, cash, delay, share, rate, minimum):
        self.start, self.delay, self.share, self.rate, self.minimum = cash, delay, share, rate, minimum
        self.sent = []  # [symbol, side, quantity, limit, arrives, cancel arrives, splits before it]
        self.trades = []  # (order index, price, splits before it, shares)
        self.splits = []  # (symbol, ratio)
        self.seen = {}  # symbol -> what its shares were worth after its last bar
        self.totals = [cash]

    def place(self, symbol, side, quantity, limit, now):
        self.sent.append([symbol, side, quantity, limit, now + self.delay, None, len(self.splits)])
        return len(self.sent)

    def later(self, symbol, since):
        """What one share from then has become since."""
        many = 1
        for name, ratio in self.splits[since:]:
            if name == symbol:
                many *= ratio
        return many

    def left(self, k):
        """Start with the quantity and take off every trade, in the order in which things happened."""
        symbol, _, quantity, _, _, _, born = self.sent[k]
        for at in range(born, len(self.splits) + 1):
            quantity -= sum(many for j, _, since, many in self.trades if (j, since) == (k, at))
            if at < len(self.splits) and self.splits[at][0] == symbol:
                quantity *= self.splits[at][1]
        return quantity

    def limit(self, k):
        symbol, side, _, limit, _, _, born = self.sent[k]
        for name, ratio in self.splits[born:]:
            if name == symbol:
                whole, rest = divmod(limit, ratio)
                limit = whole + (1 if rest and side == "sell" else 0)
        return limit

    def traded(self, k):
        return sum(many for j, _, _, many in self.trades if j == k)

    def fee(self, k):
        traded = self.traded(k)
        return max(self.minimum, traded * self.rate) if traded else 0

    def cancel(self, order, now):
        if not 1 <= order <= len(self.sent) or self.left(order - 1) == 0 or self.sent[order - 1][5] is not None:
            return False
        self.sent[order - 1][5] = now + self.delay
        return True

    def split(self, symbol, ratio):
        self.splits.append((symbol, ratio))

    def bar(self, symbol, start, end, first, high, low, last, volume):
        said = []
        for side in ("buy", "sell"):
            able = []
            for k, (name, way, _, asked, arrives, gone, _) in enumerate(self.sent):
                if (name, way) != (symbol, side) or arrives > start or gone is not None and gone <= start:
                    continue
                limit, left = self.limit(k), self.left(k)
                if asked == 0:
                    able.append((0, 0, k, first, left))
                elif side == "buy" and low < limit:
                    able.append((1, -limit, k, min(first, limit), left))
                elif side == "sell" and high > limit:
                    able.append((1, limit, k, max(first, limit), left))
            able.sort()
            for i, (_, _, k, price, left) in enumerate(able):
                before = sum(other[4] for other in able[:i])
                many = min(left, volume * self.share // 100 - before)
                if many > 0:
                    self.trades.append((k, price, len(self.splits), many))
                    said.append(f"{k + 1} {many} {price}")
        self.seen[symbol] = self.position(symbol) * last
        self.totals.append(self.cash() + sum(self.seen.values()))
        return said

    def cash(self):
        money = self.start
        for k, price, _, many in self.trades:
            money += many * (-price if self.sent[k][1] == "buy" else price)
        return money - self.costs()

    def costs(self):
        return sum(self.fee(k) for k in range(len(self.sent)))

    def order(self, order):
        k = order - 1
        return [self.traded(k), self.fee(k)] if 0 <= k < len(self.sent) else [0, 0]

    def position(self, symbol):
        held = 0
        for k, _, since, many in self.trades:
            if self.sent[k][0] == symbol:
                held += (many if self.sent[k][1] == "buy" else -many) * self.later(symbol, since)
        return held

    def result(self):
        pairs = ((a, b) for j, b in enumerate(self.totals) for a in self.totals[: j + 1])
        return [self.cash(), sum(self.seen.values()), self.costs(), max(a - b for a, b in pairs)]
