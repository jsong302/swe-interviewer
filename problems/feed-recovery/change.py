from dataclasses import dataclass


class RiskCheck:
    def __init__(self, limits_file):
        self.limits_file = limits_file
        self.position = {}  # symbol -> shares held, negative when short
        self.open = {}  # symbol -> shares in open orders, sells negative
        self.last = {}  # symbol -> last trade price

    def on_trade_price(self, symbol, price):
        self.last[symbol] = price

    def allow(self, symbol, shares, price):
        limits = self.limits_file.read()
        open_after = self.open.get(symbol, 0) + shares
        after = self.position.get(symbol, 0) + open_after
        if abs(after) > limits.max_position:
            return False
        self.open[symbol] = open_after
        last = self.last.get(symbol, price)
        if abs(price - last) * 100 > last * limits.max_percent:
            return False
        return True

    def on_fill(self, symbol, shares):
        self.position[symbol] = self.position.get(symbol, 0) + shares
        self.open[symbol] -= shares

    def on_cancel(self, symbol, shares):
        self.open[symbol] -= shares


@dataclass(frozen=True)
class Limits:
    max_position: int
    max_percent: int


class LimitsFile:
    def __init__(self, limits):
        self.limits = limits

    def read(self):
        return self.limits


class Harness:
    def __init__(self, max_position, max_percent):
        self.check = RiskCheck(LimitsFile(Limits(max_position, max_percent)))

    def tradePrice(self, symbol, price):
        self.check.on_trade_price(symbol, price)

    def allow(self, symbol, shares, price):
        return self.check.allow(symbol, shares, price)

    def fill(self, symbol, shares):
        self.check.on_fill(symbol, shares)

    def cancel(self, symbol, shares):
        self.check.on_cancel(symbol, shares)
