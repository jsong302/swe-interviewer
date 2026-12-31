# stage: 3
class OrderReports:
    def __init__(self):
        self.size, self.newer, self.done = {}, {}, {}
        self.stopped, self.trades = set(), set()

    def newest(self, id):
        while id in self.newer:
            id = self.newer[id]
        return id

    def accepted(self, id, size):
        self.size[id] = size

    def filled(self, id, trade, size):
        if trade not in self.trades:
            self.trades.add(trade)
            id = self.newest(id)
            self.done[id] = self.done.get(id, 0) + size

    def cancelled(self, id):
        self.stopped.add(self.newest(id))

    def replaced(self, oldId, newId, newSize):
        if oldId in self.newer:
            return
        self.newer[oldId] = newId
        self.size[newId] = newSize
        last = self.newest(newId)
        self.done[last] = self.done.get(last, 0) + self.done.pop(oldId, 0)
        if oldId in self.stopped:
            self.stopped.add(last)

    def status(self, id):
        id = self.newest(id)
        if id not in self.size:
            return "unknown"
        done = self.done.get(id, 0)
        if done >= self.size[id]:
            return "filled"
        if id in self.stopped:
            return "cancelled"
        return "part filled" if done else "open"

    def amounts(self, id):
        id = self.newest(id)
        done = self.done.get(id, 0)
        return [done, self.size[id] - done if self.status(id) in ("open", "part filled") else 0]
