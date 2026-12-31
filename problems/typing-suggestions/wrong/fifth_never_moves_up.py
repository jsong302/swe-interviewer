# stage: 3
from collections import defaultdict
from heapq import nsmallest


class Suggestions:
    """Keeps the four best phrases of each start, and removes the ones that are lost."""

    def __init__(self):
        self.times, self.blocked = {}, set()
        self.phrases, self.best = defaultdict(list), defaultdict(list)

    def _rank(self, phrase):
        return -self.times[phrase], phrase

    def _shown(self, phrase):
        return self.times.get(phrase, 0) > 0 and phrase not in self.blocked

    def used(self, phrase, times):
        if phrase not in self.times:
            self.times[phrase] = 0
            for end in range(1, len(phrase) + 1):
                self.phrases[phrase[:end]].append(phrase)
        self.times[phrase] += times
        self._better(phrase)

    def _better(self, phrase):
        if self._shown(phrase):
            for end in range(1, len(phrase) + 1):
                best = self.best[phrase[:end]]
                self.best[phrase[:end]] = sorted({*best, phrase}, key=self._rank)[:4]

    def _worse(self, phrase):
        for end in range(1, len(phrase) + 1):
            start = phrase[:end]
            if phrase in self.best.get(start, ()):
                self.best[start].remove(phrase)
                if self._shown(phrase):
                    self.best[start] = sorted([*self.best[start], phrase], key=self._rank)

    def suggest(self, start):
        return self.best.get(start, [])[:]

    def reduce(self, phrase, times):
        if phrase in self.times:
            self.times[phrase] = max(0, self.times[phrase] - times)
            self._worse(phrase)

    def block(self, phrase):
        self.blocked.add(phrase)
        self._worse(phrase)

    def unblock(self, phrase):
        self.blocked.discard(phrase)
        self._better(phrase)
