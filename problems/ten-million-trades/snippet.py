class Trade:
    def __init__(self, time, price, size):
        self.time = time
        self.price = price
        self.size = size


def load(lines):
    trades = []
    for line in lines:
        time, price, size = line.split(",")
        trades.append(Trade(int(time), float(price), int(size)))
    return trades


def traded_value(trades, start, end):
    total = 0.0
    for trade in trades:
        if start <= trade.time < end:
            total += trade.price * trade.size
    return total
