# stage: 1
class Suggestions:
    """Looks at every phrase for each question."""

    def __init__(self):
        self.times = {}

    def used(self, phrase, times):
        self.times[phrase] = self.times.get(phrase, 0) + times

    def suggest(self, start):
        found = [(-times, phrase) for phrase, times in self.times.items() if phrase.startswith(start)]
        return [phrase for _, phrase in sorted(found, key=lambda pair: pair[0])[:4]]
