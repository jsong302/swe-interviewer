class Suggestions:
    """Keeps every call, and counts again from the first one for each question."""

    def __init__(self):
        self.log = []

    def used(self, phrase, times):
        self.log.append(("times", phrase, times))

    def reduce(self, phrase, times):
        self.log.append(("times", phrase, -times))

    def block(self, phrase):
        self.log.append(("blocked", phrase, True))

    def unblock(self, phrase):
        self.log.append(("blocked", phrase, False))

    def suggest(self, start):
        best = []
        for phrase in {p for _, p, _ in self.log if p[: len(start)] == start}:
            times, blocked = 0, False
            for what, p, value in self.log:
                if p == phrase and what == "times":
                    times = max(0, times + value)
                elif p == phrase:
                    blocked = value
            if times and not blocked:
                best.append([times, phrase])
        chosen = []
        while best and len(chosen) < 4:
            most = max(times for times, _ in best)
            phrase = min(p for times, p in best if times == most)
            best.remove([most, phrase])
            chosen.append(phrase)
        return chosen
