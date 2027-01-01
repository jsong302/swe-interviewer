class LiveOrders:
    def __init__(self):
        self.orders = []    # open orders
        self.seen = []      # the ids of all orders received today
        self.to_send = []   # orders waiting to go out, oldest first
        self.expiries = []  # (time, order id)
        self.prices = []    # every price used today, once
        self.fills = []     # written to a file after the close

    def add(self, order):
        if order.order_id in self.seen:
            return False
        self.seen.append(order.order_id)
        self.orders.append(order)
        self.to_send.append(order)
        self.expiries.append((order.expires_at, order.order_id))
        self.expiries.sort()
        if order.price not in self.prices:
            self.prices.append(order.price)
        return True

    def cancel(self, order_id):
        for order in self.orders:
            if order.order_id == order_id:
                self.orders.remove(order)
                return order
        return None

    def next_to_send(self):
        return self.to_send.pop(0)

    def next_to_expire(self):
        """The caller skips orders that are no longer open."""
        return self.expiries.pop(0)

    def prices_between(self, low, high):
        return sorted(p for p in self.prices if low <= p <= high)

    def on_fill(self, fill):
        self.fills.append(fill)
