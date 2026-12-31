# stage: 3
from bisect import bisect_left, bisect_right
from math import inf

# What we keep about a run of consecutive trades: (highest price, lowest price, worst fall).
NOTHING = (-inf, inf, 0)


def join(earlier, later):
    high, low, fall = earlier
    later_high, later_low, later_fall = later
    return (
        max(high, later_high),
        min(low, later_low),
        max(fall, later_fall, high - later_low),
    )


class PriceHistory:
    def __init__(self):
        self.seconds = []  # the second of each trade, never decreasing
        self.place = {}  # trade id -> its position in arrival order
        # levels[k][i] sums up the 2**k trades from i * 2**k on. Only full blocks are stored.
        self.levels = [[]]

    def onTrade(self, trade_id, second, price):
        self.place[trade_id] = len(self.seconds)
        self.seconds.append(second)
        block, k = (price, price, 0), 0
        while True:
            level = self.levels[k]
            level.append(block)
            if len(level) % 2:
                return
            block = join(level[-2], level[-1])
            k += 1
            if k == len(self.levels):
                self.levels.append([])

    def worstFall(self, start, end):
        left = bisect_left(self.seconds, start)
        right = bisect_right(self.seconds, end)
        before, after, k = NOTHING, NOTHING, 0
        # Take blocks from both ends of [left, right), moving to larger blocks each time.
        while left < right:
            level = self.levels[k]
            if left % 2:
                before = join(before, level[left])
                left += 1
            if right % 2:
                right -= 1
                after = join(level[right], after)
            left //= 2
            right //= 2
            k += 1
        return join(before, after)[2]

    def correct(self, trade_id, price):
        if trade_id not in self.place:
            return False
        self._replace(self.place[trade_id], (price, price, 0))
        return True

    def cancel(self, trade_id):
        if trade_id not in self.place:
            return False
        self._replace(self.place.pop(trade_id), (0, 0, 0))
        return True

    def _replace(self, i, block):
        self.levels[0][i] = block
        for below, level in zip(self.levels, self.levels[1:]):
            i //= 2
            if i >= len(level):
                return
            level[i] = join(below[2 * i], below[2 * i + 1])
