# stage: 2
class LimitCheck:
    def __init__(self, limits, positions):
        self.limits = limits
        self.position = {symbol: positions.get(symbol, 0) for symbol in limits}
        self.buys = dict.fromkeys(limits, 0)
        self.sells = dict.fromkeys(limits, 0)
        self.groups = {}  # name -> (symbols, limit)
        self.groups_of = {symbol: [] for symbol in limits}

    def addGroup(self, name, symbols, limit):
        self.groups[name] = (symbols, limit)
        for symbol in symbols:
            self.groups_of[symbol].append(name)

    def worst(self, name):
        if name in self.groups:
            return sum(self.worst(symbol) for symbol in self.groups[name][0])
        return max(self.position[name] + self.buys[name], self.sells[name] - self.position[name])

    def send(self, id, symbol, side, size):
        before = self.worst(symbol)
        open_size = self.buys if side == "B" else self.sells
        open_size[symbol] += size
        after = self.worst(symbol)
        if after > before:
            if after > self.limits[symbol] or any(self.worst(g) > self.groups[g][1] for g in self.groups_of[symbol]):
                open_size[symbol] -= size
                return False
        return True
