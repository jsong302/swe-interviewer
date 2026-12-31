# stage: 2
class SmallExchange:
    def __init__(self):
        self.lines = {"B": {}, "S": {}}  # side -> price -> list of [id, size]
        self.where = {}  # id -> (side, price)

    def submit(self, id, side, price, size):
        others, trades = self.lines["S" if side == "B" else "B"], []
        while size and others:
            best = min(others) if side == "B" else max(others)
            if best > price if side == "B" else best < price:
                break
            line = others[best]
            first = line[0]
            traded = min(size, first[1])
            trades.append([first[0], best, traded])
            size -= traded
            first[1] -= traded
            if first[1] == 0:
                self.cancel(first[0])
        if size:
            self.where[id] = (side, price)
            self.lines[side].setdefault(price, []).append([id, size])
        return trades

    def _find(self, id):
        side, price = self.where[id]
        line = self.lines[side][price]
        return line, next(i for i, order in enumerate(line) if order[0] == id)

    def cancel(self, id):
        if id not in self.where:
            return 0
        line, i = self._find(id)
        size = line.pop(i)[1]
        side, price = self.where.pop(id)
        if not line:
            del self.lines[side][price]
        return size

    def change(self, id, price, size):
        if id not in self.where:
            return []
        side, old = self.where[id]
        line, i = self._find(id)
        if price == old and size <= line[i][1]:
            line[i][1] = size
            return []
        self.cancel(id)
        return self.submit(id, side, price, size)
