# stage: 3
from collections import deque
from heapq import heappop, heappush


class _Order:
    """While it waits, its level counts the trades. `done` is only up to date once it has left the level."""

    __slots__ = ("id", "side", "price", "size", "done", "level", "finish")

    def __init__(self, id, side, price, size):
        self.id = id
        self.side = side
        self.price = price
        self.size = size
        self.done = 0
        self.level = None
        self.finish = 0  # it is complete when its level has traded this much


class _Level:
    """Our orders at one price on one side."""

    __slots__ = ("traded", "orders")

    def __init__(self):
        self.traded = 0  # everything that traded at this price since the level was made
        self.orders = []  # heap of (finish, id, order); cancelled orders stay until they come to the top


def _rank(side, price):
    """Orders with a lower rank are filled earlier: high buy prices and low sell prices."""
    return -price if side == "B" else price


class MarketReplay:
    def __init__(self, delay):
        self._delay = delay
        self._travelling = deque()  # (arrival time, what to do, order), in order of arrival
        self._orders = {}
        self._levels = {"B": {}, "S": {}}  # side -> rank -> level
        self._ranks = {"B": [], "S": []}  # side -> heap with every key of its levels once
        self._in_front = {}  # (side, price) -> last number reported by waiting()

    def send(self, time, id, side, price, size):
        self._deliver(time)
        order = self._orders[id] = _Order(id, side, price, size)
        order.finish = self._in_front.get((side, price), 0)
        self._travelling.append((time + self._delay, self._join, order))

    def cancel(self, time, id):
        self._travelling.append((time + self._delay, self._stop, self._orders[id]))

    def waiting(self, time, side, price, size):
        self._deliver(time)
        self._in_front[side, price] = size

    def trade(self, time, price, size):
        self._deliver(time)
        completed = []
        for side in "BS":
            levels, ranks, rank = self._levels[side], self._ranks[side], _rank(side, price)
            while ranks and ranks[0] < rank:  # the market went through these prices
                level = levels.pop(heappop(ranks))
                completed += [self._complete(order) for _, _, order in level.orders if order.level]
            if rank in levels:
                level = levels[rank]
                level.traded += size
                while level.orders and level.orders[0][0] <= level.traded:
                    order = heappop(level.orders)[-1]
                    if order.level:
                        completed.append(self._complete(order))
        return sorted(completed)

    def filled(self, id):
        order = self._orders[id]
        if order.level is None:
            return order.done
        still_open = order.finish - order.level.traded  # more than its size while others are in front
        return max(0, order.size - still_open)

    def _deliver(self, time):
        """Orders and cancels that reach the market before this moment."""
        while self._travelling and self._travelling[0][0] < time:
            _, action, order = self._travelling.popleft()
            action(order)

    def _join(self, order):
        levels, rank = self._levels[order.side], _rank(order.side, order.price)
        if rank not in levels:
            levels[rank] = _Level()
            heappush(self._ranks[order.side], rank)
        order.level = level = levels[rank]
        order.finish = level.traded + order.finish + order.size
        heappush(level.orders, (order.finish, order.id, order))

    def _stop(self, order):
        order.done = self.filled(order.id)
        order.level = None

    def _complete(self, order):
        order.done = order.size
        order.level = None
        return order.id
