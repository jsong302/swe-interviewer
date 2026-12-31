# stage: 3
class KeyStore:
    """Keeps a list of changes to undo, but goes through all keys whenever the clock moves."""

    def __init__(self):
        self.now, self.entries, self.holders = 0, {}, {}
        self.log, self.marks = [], []

    def _put(self, key, entry):
        old = self.entries.pop(key, None)
        if old:
            self.holders[old[0]] -= 1
        if entry and (entry[1] is None or entry[1] > self.now):
            self.entries[key] = entry
            self.holders[entry[0]] = self.holders.get(entry[0], 0) + 1

    def _change(self, key, entry):
        self.log.append((key, self.entries.get(key)))
        self._put(key, entry)

    def set(self, key, value):
        self._change(key, (value, None))

    def setUntil(self, key, value, until):
        self._change(key, (value, until))

    def get(self, key):
        return self.entries[key][0] if key in self.entries else None

    def remove(self, key):
        existed = key in self.entries
        self._change(key, None)
        return existed

    def begin(self):
        self.marks.append(len(self.log))

    def commit(self):
        return bool(self.marks) and self.marks.pop() >= 0

    def rollback(self):
        if not self.marks:
            return False
        mark = self.marks.pop()
        while len(self.log) > mark:
            self._put(*self.log.pop())
        return True

    def count(self, value):
        return self.holders.get(value, 0)

    def advance(self, now):
        self.now = now
        for key in [k for k, (_, until) in self.entries.items() if until is not None and until <= now]:
            self._put(key, None)
