class Site:
    """Never takes a row out of the list, so that a reader can point at the last one they got."""

    def __init__(self):
        self.rows = []  # [id, price, online]
        self.last = {}  # reader -> row

    def add(self, id, price):
        if any(r[0] == id and r[2] for r in self.rows):
            return False
        place = next((i for i, r in enumerate(self.rows) if r[1] > price), len(self.rows))
        self.rows.insert(place, [id, price, True])
        return True

    def remove(self, id):
        for r in self.rows:
            if r[0] == id and r[2]:
                r[2] = False
                return True
        return False

    def nextPage(self, reader, size):
        out, seen = [], reader not in self.last
        for r in self.rows:
            if seen and r[2] and len(out) < size:
                out.append(r)
            elif not seen and r is self.last[reader]:
                seen = True
        if out:
            self.last[reader] = out[-1]
        return [r[0] for r in out]
