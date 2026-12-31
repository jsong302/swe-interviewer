# stage: 1
import re


class MessageRouter:
    """Turns each pattern into a regular expression and tries all of them."""

    def __init__(self):
        self.wanted, self.last = set(), {}

    def _fits(self, pattern, topic):
        parts = {"*": r"[a-z0-9.]+", ">": r"[a-z0-9.]+"}
        return re.fullmatch(r"\.".join(parts.get(p, p) for p in pattern.split(".")), topic) is not None

    def subscribe(self, program, pattern):
        self.wanted.add((program, pattern))

    def unsubscribe(self, program, pattern):
        before = len(self.wanted)
        self.wanted.discard((program, pattern))
        return len(self.wanted) < before

    def publish(self, topic, message):
        self.last[topic] = message
        return sorted({program for program, pattern in self.wanted if self._fits(pattern, topic)})

    def subscribeWithLast(self, program, pattern):
        self.subscribe(program, pattern)
        return [[t, m] for t, m in sorted(self.last.items()) if self._fits(pattern, t)]
