class OrderTable:
    def __init__(self, capacity):
        self.capacity, self.open = capacity, []  # [id, symbol, shares, price], oldest first

    def _find(self, id):
        return next((o for o in self.open if o[0] == id), None)

    def add(self, id, symbol, qty, price):
        if self._find(id) or len(self.open) == self.capacity:
            return False
        self.open.append([id, symbol, qty, price])
        return True

    def fill(self, id, qty):
        order = self._find(id)
        if not order:
            return -1
        if qty >= order[2]:
            self.open.remove(order)
            return 0
        order[2] -= qty
        return order[2]

    def cancel(self, id):
        order = self._find(id)
        if order:
            self.open.remove(order)
        return order is not None

    def symbolOf(self, id):
        order = self._find(id)
        return order[1] if order else None

    def exposure(self, symbol):
        return sum(q * p for _, s, q, p in self.open if s == symbol)

    def orders(self, symbol):
        return [i for i, s, _, _ in self.open if s == symbol]
