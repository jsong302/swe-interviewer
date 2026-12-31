# stage: 1
class SmallExchange:
    """One flat list. Everything that joins or joins again gets the next ticket number."""

    def __init__(self):
        self.orders, self.tickets = [], 0

    def _join(self, o):
        self.tickets += 1
        o["ticket"], o["visible"] = self.tickets, min(o["show"], o["left"])

    def submit(self, id, side, price, size):
        return self.submitPart(id, side, price, size, 10**30)

    def submitPart(self, id, side, price, size, show):
        new, trades = dict(id=id, side=side, price=price, left=size, show=show), []
        while new["left"] > 0:
            if side == "B":
                fits = [o for o in self.orders if o["side"] == "S" and o["price"] <= price]
                fits.sort(key=lambda o: (o["price"], o["id"]))
            else:
                fits = [o for o in self.orders if o["side"] == "B" and o["price"] >= price]
                fits.sort(key=lambda o: (-o["price"], o["id"]))
            if not fits:
                self._join(new)
                self.orders.append(new)
                break
            o = fits[0]
            n = min(new["left"], o["visible"])
            trades.append([o["id"], o["price"], n])
            for x, key in ((new, "left"), (o, "left"), (o, "visible")):
                x[key] -= n
            if o["visible"] == 0:
                self._join(o)
            self.orders = [x for x in self.orders if x["left"] > 0]
        return trades

    def cancel(self, id):
        left = sum(o["left"] for o in self.orders if o["id"] == id)
        self.orders = [o for o in self.orders if o["id"] != id]
        return left

    def change(self, id, price, size):
        for o in self.orders:
            if o["id"] == id:
                if o["price"] == price and size <= o["left"]:
                    o["left"], o["visible"] = size, min(size, o["visible"])
                    return []
                self.cancel(id)
                return self.submitPart(id, o["side"], price, size, o["show"])
        return []
