# stage: 1
class VenueBook:
    def __init__(self):
        self.live = []

    def add(self, id, firm, side, price, size):
        self.live.append((id, firm, side, price, size))

    def _keep(self, test):
        before = len(self.live)
        self.live = [o for o in self.live if test(o)]
        return before - len(self.live)

    def cancel(self, id):
        return self._keep(lambda o: o[0] != id) == 1

    def cancelFirm(self, firm):
        return self._keep(lambda o: o[1] != firm)

    def best(self, side):
        return self.bestWithout(side, None)

    def bestWithout(self, side, firm):
        seen = sorted((o[3], o[4]) for o in self.live if o[2] == side and o[1] != firm)
        if not seen:
            return []
        price = seen[-1][0] if side == "B" else seen[0][0]
        return [price, next(size for p, size in seen if p == price)]
