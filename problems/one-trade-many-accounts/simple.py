from fractions import Fraction


class TradeSplitter:
    """Remembers only the pieces of each trade, and hands out units one at a time."""

    def __init__(self):
        self.wishes, self.pieces, self.ended = {}, {}, set()

    def _shares(self, trade_id):
        wanted = [want for _, want in self.wishes[trade_id]]
        return [Fraction(sum(self.pieces[trade_id]) * want, sum(wanted)) for want in wanted]

    def _has(self, trade_id):
        shares = self._shares(trade_id)
        has = [share.numerator // share.denominator for share in shares]
        while trade_id in self.ended and sum(has) < sum(self.pieces[trade_id]):
            short = [share - units for share, units in zip(shares, has)]
            has[short.index(max(short))] += 1
        return has

    def start(self, trade_id, accounts, wanted):
        self.wishes[trade_id] = list(zip(accounts, wanted))
        self.pieces[trade_id] = []

    def traded(self, trade_id, qty):
        before = self._has(trade_id)
        self.pieces[trade_id].append(qty)
        return [new - old for new, old in zip(self._has(trade_id), before)]

    def finish(self, trade_id):
        before = self._has(trade_id)
        self.ended.add(trade_id)
        return [new - old for new, old in zip(self._has(trade_id), before)]

    def given(self, trade_id):
        return self._has(trade_id)

    def waiting(self, trade_id):
        return sum(self.pieces[trade_id]) - sum(self._has(trade_id))

    def holding(self, account):
        rows = [(name, units) for t in self.wishes for (name, _), units in zip(self.wishes[t], self._has(t))]
        return sum(units for name, units in rows if name == account)
