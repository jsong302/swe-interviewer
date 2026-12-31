# stage: 2
class LimitCheck:
    """Keeps only positions and open orders, and really tries every mix of complete fills."""

    def __init__(self, limits, positions):
        self.limits, self.positions = dict(limits), dict(positions)
        self.members = {symbol: [symbol] for symbol in limits}
        self.orders = {}

    def addGroup(self, name, symbols, limit):
        self.limits[name], self.members[name] = limit, symbols

    def worst(self, name):
        total = 0
        for symbol in self.members[name]:
            ends = {self.positions.get(symbol, 0)}
            for order_symbol, signed in self.orders.values():
                if order_symbol == symbol:
                    ends |= {end + signed for end in ends}
            total += max(ends) if len(self.members[name]) > 1 else max(map(abs, ends))
        return abs(total)

    def send(self, id, symbol, side, size):
        mine = [name for name, symbols in self.members.items() if symbol in symbols]
        before = [self.worst(name) for name in mine]
        self.orders[id] = (symbol, size if side == "B" else -size)
        for name, old in zip(mine, before):
            if self.worst(name) > max(old, self.limits[name]):
                del self.orders[id]
                return False
        return True

    def fill(self, id, size):
        if id in self.orders:
            symbol, signed = self.orders.pop(id)
            done = size if signed > 0 else -size
            self.positions[symbol] = self.positions.get(symbol, 0) + done
            if signed != done:
                self.orders[id] = (symbol, signed - done)

    def cancel(self, id):
        self.orders.pop(id, None)

    def setLimit(self, name, limit):
        self.limits[name] = limit
