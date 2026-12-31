class CellStore:
    """Tries every place where a block could begin, and compares it with every block in use."""

    def __init__(self, cells):
        self.cells = cells
        self.used = []  # [start, size]

    def _fits(self, start, size, others):
        return start + size <= self.cells and all(start + size <= s or s + n <= start for s, n in others)

    def take(self, size):
        for start in sorted([0] + [s + n for s, n in self.used]):
            if self._fits(start, size, self.used):
                self.used.append([start, size])
                return start
        return -1

    def giveBack(self, start):
        for block in self.used:
            if block[0] == start:
                self.used.remove(block)
                return block[1]
        return 0

    def resize(self, start, size):
        others = [b for b in self.used if b[0] != start]
        if len(others) == len(self.used):
            return -1
        if self._fits(start, size, others):
            self.used = others + [[start, size]]
            return start
        moved = self.take(size)
        if moved != -1:
            self.giveBack(start)
        return moved
