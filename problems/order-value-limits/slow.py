# stage: 2
class OrderGate:
    def __init__(self, window, trader_limit, firm_limit):
        self.window, self.trader_limit, self.firm_limit = window, trader_limit, firm_limit
        self.accepted = []

    def submit(self, time, trader, value):
        self.accepted = [a for a in self.accepted if a[0] + self.window > time]
        firm = sum(a[2] for a in self.accepted)
        mine = sum(a[2] for a in self.accepted if a[1] == trader)
        if firm + value > self.firm_limit or mine + value > self.trader_limit:
            return False
        self.accepted.append((time, trader, value))
        return True
