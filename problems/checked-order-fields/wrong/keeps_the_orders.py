# stage: 1
class Checked:
    """In the body of a class: `size = Checked(1, 100)`."""

    def __init__(self, low, high):
        self.low = low
        self.high = high
        self.values = []

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner=None):
        for known, value in self.values:
            if known is instance:
                return value
        raise AttributeError(self.name)

    def __set__(self, instance, value):
        if not self.low <= value <= self.high:
            raise ValueError(f"{self.name} must be from {self.low} to {self.high}")
        self.values = [pair for pair in self.values if pair[0] is not instance] + [(instance, value)]


# The code below connects your work to the tests. Leave it as it is.
class Order:
    size = Checked(1, 100)
    price = Checked(10, 5000)
    shown = Checked(1, 100)

    def __init__(self, gone):
        self.gone = gone

    def __del__(self):
        self.gone.append("gone")

    def __eq__(self, other):
        return (self.size, self.price, self.shown) == (other.size, other.price, other.shown)


def run(count, steps):
    gone = []
    orders = [Order(gone) for _ in range(count)]

    def answer(number, field, value):
        order = orders[number]
        try:
            if value is None:
                got = order.size if field == "size" else order.price if field == "price" else order.shown
                return got if isinstance(got, int) else f"not a whole number: {got!r}"
            if field == "size":
                order.size = value
            elif field == "price":
                order.price = value
            else:
                order.shown = value
            return "set"
        except (ValueError, AttributeError) as error:
            error.with_traceback(None)  # so that the error does not hold on to the order
            return str(error) if isinstance(error, ValueError) else "AttributeError"

    answers = [answer(*step) for step in steps]
    orders.clear()
    return {"answers": answers, "still in memory": count - len(gone)}
