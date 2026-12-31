# stage: 3
class OrderReports:
    """Keeps the facts that have arrived. Every answer is worked out from them, so their order does not matter."""

    def __init__(self):
        self._size = {}  # id -> the size that was reported with this id
        self._newer = {}  # replaced id -> an id that came later for the same order
        self._filled = {}  # newest id of an order -> everything it traded
        self._cancelled = set()  # newest ids of cancelled orders
        self._trades = set()  # numbers of the trades already counted

    def accepted(self, id, size):
        self._size[id] = size

    def filled(self, id, trade, size):
        if trade not in self._trades:
            self._trades.add(trade)
            self._add_filled(self._newest(id), size)

    def cancelled(self, id):
        self._cancelled.add(self._newest(id))

    def replaced(self, oldId, newId, newSize):
        if oldId in self._newer:
            return  # a repeated report
        self._size[newId] = newSize
        low, high = sorted((self._newest(oldId), self._newest(newId)))
        if low == high:
            return
        self._newer[low] = high
        self._add_filled(high, self._filled.pop(low, 0))
        if low in self._cancelled:
            self._cancelled.add(high)

    def status(self, id):
        newest = self._newest(id)
        size, filled = self._size.get(newest), self._filled.get(newest, 0)
        if size is None:
            return "unknown"
        if filled >= size:
            return "filled"
        if newest in self._cancelled:
            return "cancelled"
        return "part filled" if filled else "open"

    def amounts(self, id):
        newest = self._newest(id)
        filled = self._filled.get(newest, 0)
        is_open = self.status(newest) in ("open", "part filled")
        return [filled, self._size[newest] - filled if is_open else 0]

    def _add_filled(self, newest, size):
        self._filled[newest] = self._filled.get(newest, 0) + size

    def _newest(self, id):
        """The newest known id of the order. Every id on the way then points straight to it."""
        newest = id
        while newest in self._newer:
            newest = self._newer[newest]
        while id != newest:
            self._newer[id], id = newest, self._newer[id]
        return newest
