# stage: 3
import heapq
import math

LARGEST = 64  # no block has more cells than this
NONE = math.inf


class _Starts:
    """The first cells of all gaps of one length, smallest first."""

    def __init__(self):
        self._heap = []
        self._is_gap = {}  # one entry for each start in the heap: does it still begin such a gap?

    def add(self, start):
        if start not in self._is_gap:
            heapq.heappush(self._heap, start)
        self._is_gap[start] = True

    def remove(self, start):
        self._is_gap[start] = False  # it leaves the heap when it reaches the top

    def first(self):
        while self._heap and not self._is_gap[self._heap[0]]:
            del self._is_gap[heapq.heappop(self._heap)]
        return self._heap[0] if self._heap else NONE


class CellStore:
    def __init__(self, cells):
        self._blocks = {}  # start -> length of each block in use
        self._gaps = {}  # start -> length of each longest stretch of free cells
        self._gap_ending_at = {}  # first cell after a gap -> start of that gap
        # Starts of gaps by length. The last one also holds every longer gap.
        self._starts = [_Starts() for _ in range(LARGEST + 1)]
        self._first = [NONE] * (LARGEST + 1)  # what first() of each of them returns
        self._open_gap(0, cells)

    def take(self, size):
        start = min(self._first[size:])
        if start == NONE:
            return -1
        length = self._close_gap(start)
        self._blocks[start] = size
        self._open_gap(start + size, length - size)
        return start

    def giveBack(self, start):
        size = self._blocks.pop(start, 0)
        if size == 0:
            return 0
        first, end = start, start + size
        if start in self._gap_ending_at:
            first = self._gap_ending_at[start]
            self._close_gap(first)
        end += self._close_gap(end)
        self._open_gap(first, end - first)
        return size

    def resize(self, start, size):
        if start not in self._blocks:
            return -1
        end = start + self._blocks[start]
        room = self._blocks[start] + self._gaps.get(end, 0)
        if size <= room:
            self._close_gap(end)
            self._blocks[start] = size
            self._open_gap(start + size, room - size)
            return start
        old = self.giveBack(start)
        moved = self.take(size)
        if moved == -1:
            self.take(old)
        return moved

    def _open_gap(self, start, length):
        if length > 0:
            self._gaps[start] = length
            self._gap_ending_at[start + length] = start
            kind = min(length, LARGEST)
            self._starts[kind].add(start)
            self._first[kind] = min(self._first[kind], start)

    def _close_gap(self, start):
        """Forgets the gap that begins here and returns its length, or 0 if there is none."""
        length = self._gaps.pop(start, 0)
        if length > 0:
            del self._gap_ending_at[start + length]
            kind = min(length, LARGEST)
            self._starts[kind].remove(start)
            self._first[kind] = self._starts[kind].first()
        return length
