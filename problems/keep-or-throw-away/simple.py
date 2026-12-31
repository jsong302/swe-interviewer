class KeyStore:
    """Copies everything when a transaction begins, and checks the time only when somebody looks."""

    def __init__(self):
        self.now = 0
        self.saved = [{}]  # one full copy for each open transaction, the current one last

    def _alive(self):
        return {k: value for k, (value, until) in self.saved[-1].items() if until is None or until > self.now}

    def set(self, key, value):
        self.saved[-1][key] = (value, None)

    def setUntil(self, key, value, until):
        self.saved[-1][key] = (value, until)

    def get(self, key):
        return self._alive().get(key)

    def remove(self, key):
        existed = key in self._alive()
        self.saved[-1].pop(key, None)
        return existed

    def begin(self):
        self.saved.append(dict(self.saved[-1]))

    def commit(self):
        if len(self.saved) == 1:
            return False
        del self.saved[-2]
        return True

    def rollback(self):
        if len(self.saved) == 1:
            return False
        self.saved.pop()
        return True

    def count(self, value):
        return list(self._alive().values()).count(value)

    def advance(self, now):
        self.now = now
