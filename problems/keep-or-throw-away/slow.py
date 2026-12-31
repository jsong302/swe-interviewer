# stage: 2
class KeyStore:
    """One layer of changes for each open transaction. A question looks through the layers."""

    def __init__(self):
        self.layers = [{}]  # key -> value, or None if the key was removed in this layer

    def set(self, key, value):
        self.layers[-1][key] = value

    def get(self, key):
        for layer in reversed(self.layers):
            if key in layer:
                return layer[key]
        return None

    def remove(self, key):
        existed = self.get(key) is not None
        if existed:
            self.layers[-1][key] = None
        return existed

    def begin(self):
        self.layers.append({})

    def commit(self):
        if len(self.layers) == 1:
            return False
        changes = self.layers.pop()
        self.layers[-1].update(changes)
        return True

    def rollback(self):
        if len(self.layers) == 1:
            return False
        self.layers.pop()
        return True

    def count(self, value):
        seen = {}
        for layer in self.layers:
            seen.update(layer)
        return sum(held == value for held in seen.values())
