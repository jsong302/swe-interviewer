class GatewayError(Exception):
    pass


class Order:
    def __init__(self, size):
        self.size = size
        self.status = "sent"


class OrderDesk:
    def __init__(self, gateway, screen):
        self.gateway = gateway
        self.screen = screen
        self.orders = {}  # order id -> Order, until it is finished
        self.stopped = False

    def place(self, id, size):
        if self.stopped:
            return False
        self.orders[id] = Order(size)
        self.gateway.send(id, size)
        return True

    def change(self, id, size):
        order = self.orders.get(id)
        if order is None or order.status == "sent":
            return False
        self.gateway.change(id, size)
        return True

    def stop(self):
        self.stopped = True
        for id, order in self.orders.items():
            if order.status == "open":
                order.status = "cancelling"
                self.gateway.cancel(id)
        self.screen.show("STOPPED")

    def on_accepted(self, id):
        self.orders[id].status = "open"

    def on_finished(self, id):
        del self.orders[id]


# Everything below only drives the desk with a pretend exchange and screen.
class PretendExchange:
    def __init__(self):
        self.cancels, self.failures = [], 0

    def send(self, id, size):
        pass

    def change(self, id, size):
        pass

    def cancel(self, id):
        if self.failures:
            self.failures -= 1
            raise GatewayError("not connected")
        self.cancels.append(id)


class PretendScreen:
    def __init__(self):
        self.text = "TRADING"

    def show(self, text):
        self.text = text


class DeskScript:
    def __init__(self):
        self.gateway, self.shown = PretendExchange(), PretendScreen()
        self.desk = OrderDesk(self.gateway, self.shown)

    def place(self, id, size):
        return self.desk.place(id, size)

    def resize(self, id, size):
        return self.desk.change(id, size)

    def stop(self):
        try:
            self.desk.stop()
        except GatewayError:
            pass  # the service writes it to its log and goes on

    def timer(self):
        pass

    def accepted(self, id):
        self.desk.on_accepted(id)

    def finished(self, id):
        self.desk.on_finished(id)

    def failCancels(self, count):
        self.gateway.failures = count

    def cancels(self):
        return sorted(self.gateway.cancels)

    def screen(self):
        return self.shown.text
