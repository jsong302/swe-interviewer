"""Remembers what every trade looked like after each message. A day is the difference between two evenings."""


class SettlementDesk:
    def __init__(self):
        self.day = 1
        self.received = {}  # id -> all messages so far
        self.held = set()
        self.looks = []  # (day, id, what counts now)

    def state(self, id):
        got = self.received.get(id, [])
        first = [m for m in got if m[0] == "trade"]
        if not first or any(m[0] == "cancel" for m in got):
            return None
        buyer, seller, symbol, qty, price = first[0][1]
        amends = [(m[1], m[2], m[3]) for m in got if m[0] == "amend"]
        version, qty, price = max(amends, default=(1, qty, price))
        return version, (buyer, seller, symbol, qty, price)

    def receive(self, id, *message):
        before = self.state(id)
        self.received.setdefault(id, []).append(message)
        self.look(id)
        return before != self.state(id)

    def look(self, id):
        now = self.state(id)
        self.looks.append((self.day, id, now[1] if now and id not in self.held else None))

    def trade(self, id, *what):
        return self.receive(id, "trade", what)

    def amend(self, id, version, qty, price):
        return self.receive(id, "amend", version, qty, price)

    def cancel(self, id, version):
        return self.receive(id, "cancel", version)

    def hold(self, id):
        if self.state(id) is None or id in self.held:
            return False
        self.held.add(id)
        self.look(id)
        return True

    def release(self, id):
        if self.state(id) is None or id not in self.held:
            return False
        self.held.remove(id)
        self.look(id)
        return True

    def closeDay(self):
        self.day += 1
        return self.day - 1

    def evening(self, day):
        """Everything each member would hold if all trades that counted on this evening were settled at once."""
        last = {id: what for d, id, what in self.looks if d <= day}
        total = {}
        for what in last.values():
            if what:
                buyer, seller, symbol, qty, price = what
                fee = -(-qty * price // 10000)
                for who, name, amount in (
                    (buyer, symbol, qty), (seller, symbol, -qty),
                    (buyer, None, -qty * price - fee), (seller, None, qty * price - fee),
                ):
                    total[who, name] = total.get((who, name), 0) + amount
        return total

    def net(self, day):
        now, before = self.evening(day), self.evening(day - 1)
        return {k: now.get(k, 0) - before.get(k, 0) for k in now.keys() | before.keys()}

    def shares(self, member, symbol):
        return self.net(self.day).get((member, symbol), 0)

    def cash(self, member):
        return self.net(self.day).get((member, None), 0)

    def mostOwing(self, count):
        return [m for c, m in sorted((c, m) for (m, name), c in self.net(self.day).items() if name is None and c < 0)][:count]

    def statement(self, day, member):
        net = {name: v for (m, name), v in self.net(day).items() if m == member and v}
        lines = [f"{s} {net[s]}" for s in sorted(k for k in net if k)]
        return lines + ([f"CASH {net[None]}"] if None in net else [])
