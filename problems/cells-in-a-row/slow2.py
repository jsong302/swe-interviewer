# stage: 2
LARGEST = 64


class CellStore:
    """Groups the gaps by length, and looks through a whole group for its lowest start."""

    def __init__(self, cells):
        self.blocks, self.gaps, self.ends = {}, {}, {}
        self.groups = [set() for _ in range(LARGEST + 1)]
        self._open(0, cells)

    def _open(self, start, length):
        if length:
            self.gaps[start], self.ends[start + length] = length, start
            self.groups[min(length, LARGEST)].add(start)

    def _close(self, start):
        length = self.gaps.pop(start, 0)
        if length:
            del self.ends[start + length]
            self.groups[min(length, LARGEST)].remove(start)
        return length

    def take(self, size):
        start = min((min(group) for group in self.groups[size:] if group), default=-1)
        if start != -1:
            length = self._close(start)
            self.blocks[start] = size
            self._open(start + size, length - size)
        return start

    def giveBack(self, start):
        size = self.blocks.pop(start, 0)
        if size:
            first = self.ends.get(start, start)
            length = (self._close(first) if first < start else 0) + size + self._close(start + size)
            self._open(first, length)
        return size
