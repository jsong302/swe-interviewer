# stage: 1
from collections import deque


class Waiting:
    """Orders that wait to be sent, the most urgent first."""

    def __init__(self):
        self.levels = deque(), deque(), deque()

    def put(self, order):
        self.levels[order["urgency"] - 1].append(order)

    def take(self):
        for level in reversed(self.levels):
            if level:
                return level.popleft()
        return None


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
