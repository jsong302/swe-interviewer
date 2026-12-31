class OutboundQueue:
    def __init__(self, max_wait):
        self.max_wait, self.rows = max_wait, []  # [id, kind, added], in the order added

    def add(self, id, kind, now):
        if any(r[0] == id for r in self.rows):
            return False
        self.rows.append([id, kind, now])
        return True

    def withdraw(self, id):
        before = len(self.rows)
        self.rows = [r for r in self.rows if r[0] != id]
        return len(self.rows) < before

    def next(self, now):
        late = [r for r in self.rows if now - r[2] > self.max_wait]
        for group in (late, *([r for r in self.rows if r[1] == kind] for kind in (0, 1, 2))):
            if group:
                self.rows.remove(group[0])
                return group[0][0]
        return None

    def oldestWait(self, now):
        return max((now - r[2] for r in self.rows), default=0)
