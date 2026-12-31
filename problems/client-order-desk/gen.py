CLIENTS = ("ash", "birch", "cedar")
SYMBOLS = ("ACME", "BOLT", "CORK")


class Book:
    """What the exchange would know, so that the messages it sends make sense."""

    def __init__(self, rng):
        self.rng, self.orders, self.n = rng, {}, 0

    def new(self, qty):
        self.n += 1
        id = f"A{self.n}"
        self.orders[id] = {"left": qty, "sent": [], "late": [], "next": 1}
        return id

    def some(self):
        ids = list(self.orders)
        recent = ids[-6:]
        return self.rng.choice(recent if self.rng.random() < 0.8 else ids) if ids else "A0"

    def fill(self, id):
        rng, o = self.rng, self.orders.get(id)
        if o is None:
            return ["filled", [id, 1, 10]]
        if o["sent"] and rng.random() < 0.35:
            return ["filled", [id, *rng.choice(o["sent"])]]  # sent again
        if o["late"] and (rng.random() < 0.6 or o["left"] == 0):
            f = o["late"].pop(rng.randrange(len(o["late"])))
        elif o["left"] == 0:
            return ["filled", [id, *(rng.choice(o["sent"]) if o["sent"] else (1, 10))]]
        else:
            f = self.cut(o)
            if o["left"] and rng.random() < 0.4:
                o["late"].append(f)
                f = self.cut(o)
        o["sent"].append(f)
        return ["filled", [id, *f]]

    def cut(self, o):
        qty = o["left"] if self.rng.random() < 0.2 else self.rng.randint(1, o["left"])
        o["left"] -= qty
        o["next"] += 1
        return (o["next"] - 1, qty)

    def replace(self, id):
        rng, o = self.rng, self.orders.get(id)
        if o is None:
            return ["replace", [id, 50]]
        filled = sum(q for _, q in o["sent"])
        late = sum(q for _, q in o["late"])
        size = filled + late + o["left"]
        r = rng.random()
        if r < 0.45:  # bigger: it may be refused, so the exchange fills only the old size
            return ["replace", [id, size + rng.choice((1, 10, 40, 100))]]
        if r < 0.55 and filled and not late:
            return ["replace", [id, rng.randint(1, filled)]]  # too small
        if o["left"] < 2:
            return ["replace", [id, size]]
        o["left"] = rng.randint(1, o["left"])
        return ["replace", [id, filled + late + o["left"]]]


def gen(stage, rng):
    book, calls = Book(rng), []
    clients = CLIENTS[: rng.randint(1, 3)]
    for c in clients:
        if rng.random() < 0.95:
            calls.append(["setLimit", [c, rng.choice((3000, 10000, 20000, 50000))]])
    for s in SYMBOLS:
        if rng.random() < 0.9:
            calls.append(["price", [s, rng.choice((10, 50, 99, 100))]])
    for _ in range(rng.randint(5, 45)):
        r, c, s = rng.random(), rng.choice(clients), rng.choice(SYMBOLS)
        if stage > 1 and rng.random() < 0.15:
            calls.append(book.replace(book.some()))
        elif r < 0.27:
            qty = rng.choice((1, 10, 50, 100, 100, 200))
            calls.append(["submit", [book.new(qty), c, s, rng.choice(("BUY", "SELL")), qty]])
        elif r < 0.50:
            calls.append(book.fill(book.some()))
        elif r < 0.58:
            calls.append(["cancel", [book.some()]])
        elif r < 0.63:
            calls.append(["cancelled", [book.some()]])
        elif r < 0.65:
            calls.append(["cancelAll", [c]])
        elif r < 0.70:
            calls.append(["price", [s, rng.choice((10, 50, 99, 100, 180))]])
        elif r < 0.71:
            calls.append(["setLimit", [c, rng.choice((0, 5000, 20000))]])
        elif r < 0.88:
            calls.append(["exposure", [c]])
        elif r < 0.94:
            calls.append(["working", [c]])
        elif r < 0.96:
            calls.append(["position", [c, s]])
        else:
            calls.append(["journal", [c, rng.choice((1, 3, 100))]])
    for c in clients:
        calls += [["exposure", [c]], ["working", [c]], ["journal", [c, 100]]]
        calls += [["position", [c, s]] for s in SYMBOLS]
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage < 3:
        return None
    clients = [f"C{i}" for i in range(200)]
    symbols = [f"S{i}" for i in range(500)]
    owns = {c: rng.sample(symbols, 10) for c in clients}
    price = {s: rng.randint(1000, 20000) for s in symbols}
    calls = [["price", [s, p]] for s, p in price.items()] + [["setLimit", [c, 10**12]] for c in clients]
    live, n = [], 0
    for i in range(30000):
        # Half of the orders come from one client, and most of them stay in the market.
        c = clients[0] if i % 2 else rng.choice(clients)
        s = rng.choice(owns[c])
        n += 1
        qty = rng.randint(2, 50) * 10
        calls.append(["submit", [f"A{n}", c, s, rng.choice(("BUY", "SELL")), qty]])
        live.append((f"A{n}", qty))
        r = rng.random()
        if r < 0.5:
            s = rng.choice(symbols)
            calls.append(["price", [s, price[s] + rng.randint(-50, 50)]])
        if r < 0.3:
            calls.append(["exposure", [c]])
        elif r < 0.5:
            calls.append(["filled", [live[-1][0], 1, qty // 2]])
        elif r < 0.6:
            id, qty = live[rng.randrange(len(live))]
            calls.append(["replace", [id, qty + 10]])
        elif r < 0.7:
            calls.append(["cancel", [live[rng.randrange(len(live))][0]]])
        elif r < 0.85:
            quiet = rng.choice(clients[1:])
            calls.append(["working", [quiet]])
            calls.append(["journal", [quiet, 5]])
        else:
            calls.append(["journal", [rng.choice(clients), 5]])
        calls.append(["journal", [rng.choice(clients), 3]])
    calls.append(["cancelAll", [clients[0]]])
    return {"init": [], "calls": calls}
