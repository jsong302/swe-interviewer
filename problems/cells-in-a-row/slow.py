# stage: 2
from bisect import bisect_left


class CellStore:
    """Keeps the gaps in order and looks through them from the left."""

    def __init__(self, cells):
        self.blocks = {}
        self.gaps = [[0, cells]] if cells else []

    def take(self, size):
        for i, (start, length) in enumerate(self.gaps):
            if length >= size:
                self.blocks[start] = size
                if length == size:
                    del self.gaps[i]
                else:
                    self.gaps[i] = [start + size, length - size]
                return start
        return -1

    def giveBack(self, start):
        size = self.blocks.pop(start, 0)
        if not size:
            return 0
        i, length = bisect_left(self.gaps, [start, 0]), size
        if i < len(self.gaps) and self.gaps[i][0] == start + size:
            length += self.gaps.pop(i)[1]
        if i and sum(self.gaps[i - 1]) == start:
            self.gaps[i - 1][1] += length
        else:
            self.gaps.insert(i, [start, length])
        return size
