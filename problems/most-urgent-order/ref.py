import heapq
import itertools


class Waiting:
    """Orders that wait to be sent, the most urgent first."""

    def __init__(self):
        self.heap = []
        self.numbers = itertools.count()

    def put(self, order):
        heapq.heappush(self.heap, (-order["urgency"], next(self.numbers), order))

    def take(self):
        if not self.heap:
            return None
        return heapq.heappop(self.heap)[-1]


# The code below connects your work to the tests. Leave it as it is.
def run(actions):
    waiting, taken, last, orders, copies = Waiting(), [], None, [], []
    for name, *values in actions + [["take the rest"]] * len(actions):
        if name == "put":
            orders.append(dict(zip(("id", "urgency", "time"), values)))
            copies.append(orders[-1].copy())
            waiting.put(orders[-1])
        elif name == "put back":
            waiting.put(last)
        else:
            last = waiting.take()
            if last is not None:
                orders.append(last)
            if last is not None or name == "take":
                taken.append(last and last["id"])
        if any(order not in copies for order in orders):
            return ["the queue changed an order"]
    return taken
