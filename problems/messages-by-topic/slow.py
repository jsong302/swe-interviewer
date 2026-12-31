# stage: 2
class MessageRouter:
    def __init__(self):
        self.programs = {}  # pattern, as a tuple of levels -> programs

    def subscribe(self, program, pattern):
        self.programs.setdefault(tuple(pattern.split(".")), set()).add(program)

    def unsubscribe(self, program, pattern):
        key = tuple(pattern.split("."))
        if program not in self.programs.get(key, ()):
            return False
        self.programs[key].remove(program)
        if not self.programs[key]:
            del self.programs[key]
        return True

    def publish(self, topic, message):
        levels, found = topic.split("."), set()
        for pattern, programs in self.programs.items():
            if fits(pattern, levels):
                found |= programs
        return sorted(found)


def fits(pattern, levels):
    if pattern[-1] == ">":
        pattern = pattern[:-1]
        if len(levels) <= len(pattern):
            return False
    elif len(levels) != len(pattern):
        return False
    return all(p in ("*", level) for p, level in zip(pattern, levels))
