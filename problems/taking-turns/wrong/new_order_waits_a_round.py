# stage: 1
from heapq import heappop, heappush


class OpenOrders:
    """Which order numbers are open. Counting, finding and closing all take logarithmic time."""

    def __init__(self, size):
        self.count = 0
        self.tree = [0] * (size + 1)
        self.top = 1 << size.bit_length()

    def change(self, number, by):
        self.count += by
        while number < len(self.tree):
            self.tree[number] += by
            number += number & -number

    def up_to(self, number):
        """How many open orders have this number or a lower one."""
        total = 0
        while number:
            total += self.tree[number]
            number &= number - 1
        return total

    def nth(self, n):
        """The number of the nth open order, counting from 1."""
        number, step = 0, self.top
        while step:
            if number + step < len(self.tree) and self.tree[number + step] < n:
                number += step
                n -= self.tree[number]
            step >>= 1
        return number + 1


def fills(kinds, values):
    orders = kinds.count("ORDER")
    open_orders = OpenOrders(orders)
    is_open = [False] * (orders + 1)
    filled = [0] * (orders + 1)
    joined = [0] * (orders + 1)  # the round in which each order arrived
    completions = []  # heap of (round, number, lots): when each order will get its final lot
    current_round = last = newest = 0  # `last` is the order that got the latest lot

    for kind, value in zip(kinds, values):
        if kind == "ORDER":
            newest += 1
            is_open[newest] = True
            joined[newest] = current_round + (last > 0)
            open_orders.change(newest, +1)
            heappush(completions, (current_round + (last > 0) + value - 1, newest, value))
        elif kind == "CANCEL":
            if is_open[value]:
                filled[value] = current_round - joined[value] + (value <= last)
                is_open[value] = False
                open_orders.change(value, -1)
        else:
            left = value
            while left and open_orders.count:
                final_round, number, lots = completions[0]
                if not is_open[number]:
                    heappop(completions)
                    continue
                served = open_orders.up_to(last)
                needed = (final_round - current_round) * open_orders.count + open_orders.up_to(number) - served
                if needed <= left:
                    heappop(completions)
                    left -= needed
                    current_round, last = final_round, number
                    filled[number] = lots
                    is_open[number] = False
                    open_orders.change(number, -1)
                else:  # nobody completes, so the turns are regular
                    rounds, place = divmod(served + left - 1, open_orders.count)
                    current_round += rounds
                    last = open_orders.nth(place + 1)
                    left = 0

    for number in range(1, orders + 1):
        if is_open[number]:
            filled[number] = current_round - joined[number] + (number <= last)
    return filled[1:]
