# stage: 2
from collections import defaultdict
from heapq import nsmallest


class Suggestions:
    """Keeps the phrases of each start together, and looks through them for each question."""

    def __init__(self):
        self.times, self.phrases = {}, defaultdict(list)

    def used(self, phrase, times):
        if phrase not in self.times:
            self.times[phrase] = 0
            for end in range(1, len(phrase) + 1):
                self.phrases[phrase[:end]].append(phrase)
        self.times[phrase] += times

    def suggest(self, start):
        return nsmallest(4, self.phrases.get(start, ()), key=lambda phrase: (-self.times[phrase], phrase))
