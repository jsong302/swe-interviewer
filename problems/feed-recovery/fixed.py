from dataclasses import dataclass


class RiskCheck:
    def __init__(self, limits_file):
        self.limits_file = limits_file
        self.limits = limits_file.read()
        self.position = {}  # symbol -> shares held, negative when short
        self.open_buys = {}  # symbol -> shares in open buy orders
        self.open_sells = {}  # symbol -> shares in open sell orders, as a negative number
        self.last = {}  # symbol -> last trade price

    def on_timer(self):
        """Runs every 30 seconds, away from the thread that sends orders."""
        self.limits = self.limits_file.read()

    def on_trade_price(self, symbol, price):
        self.last[symbol] = price

    def allow(self, symbol, shares, price):
        limits = self.limits
        last = self.last.get(symbol)
        if last is None or abs(price - last) * 100 > last * limits.max_percent:
            return False
        side = self._side(shares)
        open_after = side.get(symbol, 0) + shares
        # The worst case: every open order on this side fills, and none on the other.
        if abs(self.position.get(symbol, 0) + open_after) > limits.max_position:
            return False
        side[symbol] = open_after
        return True

    def on_fill(self, symbol, shares):
        self.position[symbol] = self.position.get(symbol, 0) + shares
        self._side(shares)[symbol] -= shares

    def on_cancel(self, symbol, shares):
        self._side(shares)[symbol] -= shares

    def _side(self, shares):
        return self.open_buys if shares > 0 else self.open_sells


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
