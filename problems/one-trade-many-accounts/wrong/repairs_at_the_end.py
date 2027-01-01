# stage: 1
class Trade:
    def __init__(self, accounts, wanted):
        self.accounts = accounts
        self.wanted = wanted  # units each account asked for
        self.total = sum(wanted)
        self.given = [0] * len(wanted)
        self.lost = [0] * len(wanted)  # what rounding down took from each, in parts of a unit
        self.traded = 0
        self.waiting = 0  # traded, but not given to an account yet


class TradeSplitter:
    """Splits large trades among the accounts they were made for, piece by piece."""

    def __init__(self):
        self.trades = {}
        self.held = {}  # account -> units from all trades

    def start(self, trade_id, accounts, wanted):
        self.trades[trade_id] = Trade(accounts, wanted)

    def traded(self, trade_id, qty):
        trade = self.trades[trade_id]
        trade.traded += qty
        trade.waiting += qty
        exact = [trade.waiting * want for want in trade.wanted]  # in parts of a unit, total to a unit
        parts = [share // trade.total for share in exact]
        trade.lost = [share % trade.total for share in exact]
        return self._give(trade, parts)

    def finish(self, trade_id):
        trade = self.trades.pop(trade_id)
        exact = [trade.traded * want for want in trade.wanted]
        due = [share // trade.total for share in exact]
        order = sorted(range(len(due)), key=lambda i: -(exact[i] % trade.total))
        for i in order[: trade.traded - sum(due)]:
            due[i] += 1
        parts = [units - given for units, given in zip(due, trade.given)]
        return self._give(trade, parts)

    def given(self, trade_id):
        return list(self.trades[trade_id].given)

    def waiting(self, trade_id):
        return self.trades[trade_id].waiting

    def holding(self, account):
        return self.held.get(account, 0)

    def _give(self, trade, parts):
        for i, (account, units) in enumerate(zip(trade.accounts, parts)):
            trade.given[i] += units
            self.held[account] = self.held.get(account, 0) + units
        trade.waiting -= sum(parts)
        return parts
