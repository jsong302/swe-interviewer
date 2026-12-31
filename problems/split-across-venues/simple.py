"""Keeps a diary of everything that happened and counts shares in it one question at a time."""


class Router:
    def __init__(self):
        self.venues = {}  # name -> [base fee, lot, {volume: fee}]
        self.orders = {}  # id -> (side, quantity, limit)
        self.kids = []  # [order, venue, quantity, price, total or None]
        self.fills = []  # (child index, fill id, quantity, money)
        self.shown = {}  # (venue, side) -> (price, size, number of fills before the quote)

    def addVenue(self, name, fee, lot):
        if name in self.venues:
            return False
        self.venues[name] = [fee, lot, {}]
        return True

    def addTier(self, venue, volume, fee):
        if venue not in self.venues or volume in self.venues[venue][2]:
            return False
        self.venues[venue][2][volume] = fee
        return True

    def quote(self, venue, side, price, size):
        if venue in self.venues:
            self.shown[venue, side] = (price, size, len(self.fills))

    def fee(self, venue, already):
        """The fee of the next share after this many filled at the venue"""
        base, _, tiers = self.venues[venue]
        reached = [v for v in tiers if v <= already]
        return tiers[max(reached)] if reached else base

    def volume(self, venue):
        return sum(q for k, _, q, _ in self.fills if self.kids[k][1] == venue)

    def filled(self, k):
        return sum(f[2] for f in self.fills if f[0] == k)

    def open(self, k):
        _, _, quantity, _, total = self.kids[k]
        return (quantity if total is None else total) - self.filled(k)

    def shown_now(self, venue, side):
        price, size, before = self.shown[venue, side]
        for k, _, quantity, _ in self.fills[before:]:
            order, at, _, child_price, _ = self.kids[k]
            if (at, self.orders[order][0], child_price) == (venue, side, price):
                size = max(0, size - quantity)
        for k, (order, at, _, child_price, _) in enumerate(self.kids):
            if (at, self.orders[order][0], child_price) == (venue, side, price):
                size -= self.open(k)
        return size

    def submit(self, order, side, quantity, limit):
        if order in self.orders:
            return []
        self.orders[order] = (side, quantity, limit)
        return self.route(order)

    def route(self, order):
        if order not in self.orders:
            return []
        side, _, limit = self.orders[order]
        sign = 1 if side == "buy" else -1
        left, sent = list(self.venues), []
        while left:
            usable = [v for v in left if (v, side) in self.shown and sign * self.shown[v, side][0] <= sign * limit]
            if not usable:
                break
            venue = min(usable, key=lambda v: sign * 100 * self.shown[v, side][0] + self.fee(v, self.volume(v)))
            left.remove(venue)
            quantity, lot = 0, self.venues[venue][1]
            while quantity + lot <= min(self.status(order)[2], self.shown_now(venue, side)):
                quantity += lot
            if quantity:
                price = self.shown[venue, side][0]
                self.kids.append([order, venue, quantity, price, None])
                sent.append(f"{len(self.kids)} {venue} {quantity} {price}")
        return sent

    def fill(self, child, fillId, quantity):
        k = child - 1
        if not 0 <= k < len(self.kids) or quantity > self.open(k):
            return False
        order, venue, _, price, _ = self.kids[k]
        if any(i == fillId and self.kids[j][1] == venue for j, i, _, _ in self.fills):
            return False
        already, sign = self.volume(venue), 1 if self.orders[order][0] == "buy" else -1
        money = sum(100 * price + sign * self.fee(venue, already + n) for n in range(quantity))
        self.fills.append((k, fillId, quantity, money))
        return True

    def done(self, child, total):
        k = child - 1
        if not 0 <= k < len(self.kids) or self.kids[k][4] is not None:
            return False
        if not self.filled(k) <= total <= self.kids[k][2]:
            return False
        self.kids[k][4] = total
        return True

    def status(self, order):
        if order not in self.orders:
            return [0, 0, 0, 0]
        mine = [k for k, kid in enumerate(self.kids) if kid[0] == order]
        filled, still_open = sum(map(self.filled, mine)), sum(map(self.open, mine))
        money = sum(f[3] for f in self.fills if f[0] in mine)
        return [filled, still_open, self.orders[order][1] - filled - still_open, money]
