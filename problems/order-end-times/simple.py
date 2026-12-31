class OrderDesk:
    """One list of orders in placement order, searched from the start every time."""

    def __init__(self):
        self.book = []

    def _find(self, order_id, now):
        for o in self.book:
            if o["id"] == order_id and o["left"] > 0 and o["end"] > now:
                return o
        return None

    def place(self, order_id, qty, ends_at, now):
        if ends_at > now:
            self.book.append({"id": order_id, "left": qty, "end": ends_at})
        return ends_at > now

    def amend(self, order_id, ends_at, now):
        o = self._find(order_id, now)
        if o and ends_at > now:
            o["end"] = ends_at
            return True
        return False

    def fill(self, order_id, qty, now):
        o = self._find(order_id, now)
        done = min(qty, o["left"]) if o else 0
        if o:
            o["left"] -= done
        return done

    def cancel(self, order_id, now):
        o = self._find(order_id, now)
        if o:
            o["left"] = 0
        return o is not None

    def expire(self, now):
        ended = [o for o in self.book if o["left"] > 0 and o["end"] <= now]
        self.book = [o for o in self.book if o["left"] > 0 and o["end"] > now]
        return [o["id"] for o in sorted(ended, key=lambda o: o["end"])]

    def openQuantity(self):
        return sum(o["left"] for o in self.book)
