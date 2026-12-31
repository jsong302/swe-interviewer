# stage: 2
class LimitCheck:
    def __init__(self, limits, positions):
        self.lines = {symbol: [positions.get(symbol, 0), 0, 0] for symbol in limits}  # position, buys, sells
        self.groups = {}  # name -> [symbols, limit, worst]
        for symbol, limit in limits.items():
            self.groups[symbol] = [{symbol}, limit, self._worst(symbol)]

    def _worst(self, symbol):
        position, buys, sells = self.lines[symbol]
        return max(position + buys, sells - position)

    def addGroup(self, name, symbols, limit):
        self.groups[name] = [set(symbols), limit, sum(self._worst(s) for s in symbols)]

    def worst(self, name):
        return self.groups[name][2]

    def send(self, id, symbol, side, size):
        line, at = self.lines[symbol], 1 if side == "B" else 2
        rise = -self._worst(symbol)
        line[at] += size
        rise += self._worst(symbol)
        if rise == 0:
            return True
        touched = [group for group in self.groups.values() if symbol in group[0]]
        if any(worst + rise > limit for _, limit, worst in touched):
            line[at] -= size
            return False
        for group in touched:
            group[2] += rise
        return True
