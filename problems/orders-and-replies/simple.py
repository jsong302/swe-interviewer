class OrderTracker:
    """Writes down everything that happened, and reads it all again for each answer."""

    def __init__(self):
        self.log = []

    def _of(self, id, kind):
        return [value for who, what, value in self.log if who == id and what == kind]

    def _facts(self, id):
        size, traded = self._of(id, "send")[0], sum(self._of(id, "filled"))
        asked, answers = self._of(id, "ask"), self._of(id, "answer")
        agreed = [want for want, yes in zip(asked, answers) if yes]
        sizes = [want for want in agreed if want != "cancel"]
        if sizes:
            size = sizes[-1]
        over = "cancel" in agreed or traded >= size
        return size, traded, over, asked[len(answers) :]

    def send(self, id, size):
        self.log.append((id, "send", size))

    def accepted(self, id):
        self.log.append((id, "accepted", None))

    def filled(self, id, qty):
        self.log.append((id, "filled", qty))

    def confirmed(self, id):
        self.log.append((id, "answer", True))

    def refused(self, id):
        self.log.append((id, "answer", False))

    def askChange(self, id, size):
        return self._ask(id, size)

    def askCancel(self, id):
        return self._ask(id, "cancel")

    def _ask(self, id, want):
        fine = self.status(id) in ("open", "part filled", "change requested")
        if fine:
            self.log.append((id, "ask", want))
        return fine

    def openQty(self, id):
        size, traded, over, _ = self._facts(id)
        return 0 if over else size - traded

    def status(self, id):
        _, traded, over, waiting = self._facts(id)
        if over:
            return "done"
        if not self._of(id, "accepted"):
            return "sent"
        if "cancel" in waiting:
            return "cancel requested"
        if waiting:
            return "change requested"
        return "part filled" if traded else "open"
