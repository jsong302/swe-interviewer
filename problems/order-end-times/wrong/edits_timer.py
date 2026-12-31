# stage: 1
import heapq


class Order:
    def __init__(self, number, qty, ends_at):
        self.number = number
        self.qty = qty
        self.ends_at = ends_at


class OrderDesk:
    """Orders that end by themselves at a given time. Times are in milliseconds."""

    def __init__(self):
        self.orders = {}
        self.timers = []  # heap of (time, order number, order id)
        self.placed = 0
        self.open_qty = 0

    def place(self, order_id, qty, ends_at, now):
        if ends_at <= now:
            return False
        self.placed += 1
        self.orders[order_id] = Order(self.placed, qty, ends_at)
        self.open_qty += qty
        heapq.heappush(self.timers, (ends_at, self.placed, order_id))
        return True

    def amend(self, order_id, ends_at, now):
        order = self._live(order_id, now)
        if order is None or ends_at <= now:
            return False
        for i, (_, number, timer_id) in enumerate(self.timers):
            if timer_id == order_id:
                self.timers[i] = (ends_at, number, timer_id)
        order.ends_at = ends_at
        return True

    def fill(self, order_id, qty, now):
        order = self._live(order_id, now)
        if order is None:
            return 0
        filled = min(qty, order.qty)
        order.qty -= filled
        self.open_qty -= filled
        if order.qty == 0:
            self._remove(order_id)
        return filled

    def cancel(self, order_id, now):
        if self._live(order_id, now) is None:
            return False
        self._remove(order_id)
        return True

    def expire(self, now):
        ended = []
        while self.timers and self.timers[0][0] <= now:
            time, number, order_id = heapq.heappop(self.timers)
            order = self.orders.get(order_id)
            if order is None:
                continue
            if order.ends_at > time:
                heapq.heappush(self.timers, (order.ends_at, number, order_id))
                continue
            self._remove(order_id)
            ended.append(order_id)
        return ended

    def openQuantity(self):
        return self.open_qty

    def _live(self, order_id, now):
        order = self.orders.get(order_id)
        return order if order is not None and now < order.ends_at else None

    def _remove(self, order_id):
        self.open_qty -= self.orders.pop(order_id).qty
