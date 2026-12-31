# stage: 2
from collections import Counter


class KeyStore:
    """Remembers the old values of each transaction in a map of its own, and joins two maps at every inner commit."""

    def __init__(self):
        self.values, self.holders, self.before = {}, Counter(), []

    def _put(self, key, value):
        old = self.values.pop(key, None)
        if old is not None:
            self.holders[old] -= 1
        if value is not None:
            self.values[key] = value
            self.holders[value] += 1

    def _change(self, key, value):
        if self.before:
            self.before[-1].setdefault(key, self.values.get(key))
        self._put(key, value)

    def set(self, key, value):
        self._change(key, value)

    def get(self, key):
        return self.values.get(key)

    def remove(self, key):
        existed = key in self.values
        self._change(key, None)
        return existed

    def begin(self):
        self.before.append({})

    def commit(self):
        if not self.before:
            return False
        inner = self.before.pop()
        if self.before:
            for key, value in inner.items():
                self.before[-1].setdefault(key, value)
        return True

    def rollback(self):
        if not self.before:
            return False
        for key, value in self.before.pop().items():
            self._put(key, value)
        return True

    def count(self, value):
        return self.holders[value]
