# stage: 1
class OrderTable:
    """Open orders, kept in arrays made once at the start of the day."""

    def __init__(self, capacity):
        self.symbol = [None] * capacity
        self.id = [None] * capacity
        self.qty = [0] * capacity  # shares still open, 0 when the row is not in use
        self.price = [0] * capacity
        self.free = list(range(capacity - 1, -1, -1))
        self.row_of = {}  # order id -> row
        self.rows_of = {}  # symbol -> rows, oldest order first

    def add(self, id, symbol, qty, price):
        if id in self.row_of or not self.free:
            return False
        row = self.free.pop()
        self.symbol[row] = symbol
        self.id[row] = id
        self.qty[row] = qty
        self.price[row] = price
        self.row_of[id] = row
        self.rows_of.setdefault(symbol, []).append(row)
        return True

    def fill(self, id, qty):
        if id not in self.row_of:
            return -1
        row = self.row_of[id]
        left = max(0, self.qty[row] - qty)
        self.qty[row] = left
        if left == 0:
            self._close(id)
        return left

    def cancel(self, id):
        if id not in self.row_of:
            return False
        self._close(id)
        return True

    def symbolOf(self, id):
        row = self.row_of.get(id)
        return None if row is None else self.symbol[row]

    def exposure(self, symbol):
        return sum(self.qty[row] * self.price[row] for row in self._open_rows(symbol))

    def orders(self, symbol):
        return [self.id[row] for row in self._open_rows(symbol)]

    def _close(self, id):
        row = self.row_of.pop(id)
        self.qty[row] = 0
        self.free.append(row)

    def _open_rows(self, symbol):
        """Drops the rows of finished orders, then returns what is left."""
        rows = [row for row in dict.fromkeys(self.rows_of.get(symbol, [])) if self.qty[row] > 0 and self.symbol[row] == symbol]
        self.rows_of[symbol] = rows
        return rows
