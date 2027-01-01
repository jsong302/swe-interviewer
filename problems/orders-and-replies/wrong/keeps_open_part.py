# stage: 1
from collections import deque

CANCEL = None


class Order:
    def __init__(self, size):
        self.size = size
        self.traded = 0
        self.accepted = False
        self.cancelled = False
        self.requests = deque()  # not answered yet, oldest first: the size asked for, or CANCEL

    def done(self):
        return self.cancelled or self.traded >= self.size

    def can_ask(self):
        return self.accepted and not self.done() and CANCEL not in self.requests


class OrderTracker:
    """What we know about our orders from the messages of the exchange."""

    def __init__(self):
        self.orders = {}

    def send(self, id, size):
        self.orders[id] = Order(size)

    def accepted(self, id):
        self.orders[id].accepted = True

    def filled(self, id, qty):
        self.orders[id].traded += qty

    def askChange(self, id, size):
        order = self.orders[id]
        if not order.can_ask():
            return False
        order.requests.append(max(0, size - order.traded))
        return True

    def askCancel(self, id):
        order = self.orders[id]
        if not order.can_ask():
            return False
        order.requests.append(CANCEL)
        return True

    def confirmed(self, id):
        order = self.orders[id]
        if not order.requests:
            return
        size = order.requests.popleft()
        if size is CANCEL:
            order.cancelled = True
        else:
            order.size = order.traded + size

    def refused(self, id):
        order = self.orders[id]
        if order.requests:
            order.requests.popleft()

    def openQty(self, id):
        order = self.orders[id]
        return 0 if order.done() else order.size - order.traded

    def status(self, id):
        order = self.orders[id]
        if order.done():
            return "done"
        if not order.accepted:
            return "sent"
        if order.requests:
            return "cancel requested" if order.requests[-1] is CANCEL else "change requested"
        return "part filled" if order.traded > 0 else "open"
