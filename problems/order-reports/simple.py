class OrderReports:
    """Remembers the reports themselves and answers each question from the whole pile."""

    def __init__(self):
        self.pile = set()

    def accepted(self, *report):
        self.pile.add(("accepted", *report))

    def filled(self, *report):
        self.pile.add(("filled", *report))

    def cancelled(self, *report):
        self.pile.add(("cancelled", *report))

    def replaced(self, *report):
        self.pile.add(("replaced", *report))

    def _answer(self, id):
        links = [r for r in self.pile if r[0] == "replaced"]
        ids = {id}
        while True:  # spread over the links until nothing is added
            more = {x for _, old, new, _ in links if old in ids or new in ids for x in (old, new)} - ids
            if not more:
                break
            ids |= more
        (last,) = ids - {old for _, old, _, _ in links}
        sizes = [r[2] for r in self.pile if r[0] == "accepted" and r[1] == last]
        sizes += [size for _, _, new, size in links if new == last]
        done = sum(r[3] for r in self.pile if r[0] == "filled" and r[1] in ids)
        if not sizes:
            return "unknown", done, 0
        if done >= sizes[0]:
            return "filled", done, 0
        if any(r[0] == "cancelled" and r[1] in ids for r in self.pile):
            return "cancelled", done, 0
        return "part filled" if done else "open", done, sizes[0] - done

    def status(self, id):
        return self._answer(id)[0]

    def amounts(self, id):
        return list(self._answer(id)[1:])
