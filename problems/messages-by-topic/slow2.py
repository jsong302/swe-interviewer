# stage: 3
from collections import defaultdict


class MessageRouter:
    def __init__(self):
        self.by_shape = defaultdict(set)  # pattern -> programs
        self.last = {}

    def subscribe(self, program, pattern):
        self.by_shape[pattern].add(program)

    def unsubscribe(self, program, pattern):
        if program not in self.by_shape.get(pattern, ()):
            return False
        self.by_shape[pattern].remove(program)
        return True

    def publish(self, topic, message):
        self.last[topic] = message
        starts, found = [""], set()
        for level in topic.split("."):
            for start in starts:
                found |= self.by_shape.get(start + ">", set())
            starts = [start + key + "." for start in starts for key in (level, "*")]
        for start in starts:
            found |= self.by_shape.get(start[:-1], set())
        return sorted(found)

    def subscribeWithLast(self, program, pattern):
        self.subscribe(program, pattern)
        parts = pattern.split(".")
        return sorted([topic, message] for topic, message in self.last.items() if fits(parts, topic.split(".")))


def fits(pattern, levels):
    if pattern[-1] == ">":
        return len(levels) >= len(pattern) and fits(pattern[:-1] + ["*"], levels[: len(pattern)])
    return len(levels) == len(pattern) and all(p in ("*", level) for p, level in zip(pattern, levels))
