"""Keeps only the list of things that happened, and works out every answer from the start of the day."""


class OrderDesk:
    def __init__(self):
        self.limits, self.prices, self.events = {}, {}, []

    def setLimit(self, client, limit):
        self.limits[client] = limit

    def price(self, symbol, price):
        self.prices[symbol] = price

    def orders(self):
        """All accepted orders as dicts, in queue order."""
        out = []
        for kind, id, a in self.events:
            if kind == "SUBMIT":
                client, symbol, side, qty = a
                out.append({"id": id, "client": client, "symbol": symbol, "sign": 1 if side == "BUY" else -1, "qty": qty, "fills": {}, "asked": False, "over": False})
                continue
            o = next(o for o in out if o["id"] == id)
            if kind == "FILL":
                o["fills"][a[0]] = a[1]
            elif kind == "CANCEL":
                o["asked"] = True
            elif kind == "CANCELLED":
                o["over"] = True
            else:
                if a[1] > a[0]:
                    out = [x for x in out if x is not o] + [o]
                o["qty"] = a[1]
        for o in out:
            o["done"] = sum(o["fills"].values())
            o["left"] = 0 if o["over"] else o["qty"] - o["done"]
        return out

    def find(self, id):
        return next((o for o in self.orders() if o["id"] == id and o["left"] > 0), None)

    def risk(self, client, extra=()):
        mine = [(o["symbol"], o["sign"], o["done"], o["left"]) for o in self.orders() if o["client"] == client] + list(extra)
        total = 0
        for s in {m[0] for m in mine}:
            held = sum(sign * done for sym, sign, done, _ in mine if sym == s)
            up = sum(left for sym, sign, _, left in mine if sym == s and sign > 0)
            down = sum(left for sym, sign, _, left in mine if sym == s and sign < 0)
            total += max(abs(held + b - d) for b in (0, up) for d in (0, down)) * self.prices[s]
        return total

    def fits(self, client, symbol, sign, qty):
        new = self.risk(client, [(symbol, sign, 0, qty)])
        return new <= max(self.limits.get(client, 0), self.risk(client))

    def submit(self, id, client, symbol, side, qty):
        if symbol not in self.prices:
            return "NO_PRICE"
        if not self.fits(client, symbol, 1 if side == "BUY" else -1, qty):
            return "OVER_LIMIT"
        self.events.append(("SUBMIT", id, (client, symbol, side, qty)))
        return "ACCEPTED"

    def replace(self, id, newQty):
        o = self.find(id)
        if not o or o["asked"]:
            return "NOT_WORKING"
        if newQty <= o["done"]:
            return "TOO_SMALL"
        if newQty > o["qty"] and not self.fits(o["client"], o["symbol"], o["sign"], newQty - o["qty"]):
            return "OVER_LIMIT"
        self.events.append(("REPLACE", id, (o["qty"], newQty)))
        return "ACCEPTED"

    def cancel(self, id):
        o = self.find(id)
        if not o or o["asked"]:
            return False
        self.events.append(("CANCEL", id, ()))
        return True

    def cancelAll(self, client):
        return [id for id in self.working(client) if self.cancel(id)]

    def filled(self, id, number, qty):
        o = self.find(id)
        if not o or number in o["fills"]:
            return False
        self.events.append(("FILL", id, (number, qty)))
        return True

    def cancelled(self, id):
        if not self.find(id):
            return False
        self.events.append(("CANCELLED", id, ()))
        return True

    def working(self, client):
        return [o["id"] for o in self.orders() if o["client"] == client and o["left"] > 0 and not o["asked"]]

    def position(self, client, symbol):
        return sum(o["sign"] * o["done"] for o in self.orders() if o["client"] == client and o["symbol"] == symbol)

    def exposure(self, client):
        return self.risk(client)

    def journal(self, client, count):
        owner = {id: a[0] for kind, id, a in self.events if kind == "SUBMIT"}
        lines = []
        for n, (kind, id, a) in enumerate(self.events, 1):
            if owner[id] == client:
                shown = {"SUBMIT": lambda: (a[2], a[3], a[1]), "FILL": lambda: (a[1],), "REPLACE": lambda: a}.get(kind, tuple)()
                lines.append(" ".join(map(str, (n, kind, id, *shown))))
        return lines[-count:]
