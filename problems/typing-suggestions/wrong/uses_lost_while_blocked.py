# stage: 3
from bisect import bisect_left, insort
from collections import defaultdict

SHOWN = 4


class Suggestions:
    def __init__(self):
        self._times = {}  # phrase -> how often it was used
        self._blocked = set()
        self._ranked = defaultdict(list)  # start -> (-times, phrase) of all its phrases that may be shown, best first

    def used(self, phrase, times):
        if phrase not in self._blocked:
            self._set_times(phrase, self._times.get(phrase, 0) + times)

    def suggest(self, start):
        return [phrase for _, phrase in self._ranked.get(start, [])[:SHOWN]]

    def reduce(self, phrase, times):
        self._set_times(phrase, max(0, self._times.get(phrase, 0) - times))

    def block(self, phrase):
        self._take_out(phrase)
        self._blocked.add(phrase)

    def unblock(self, phrase):
        if phrase in self._blocked:
            self._blocked.remove(phrase)
            self._put_in(phrase)

    def _set_times(self, phrase, times):
        self._take_out(phrase)
        self._times[phrase] = times
        self._put_in(phrase)

    def _put_in(self, phrase):
        if self._may_be_shown(phrase):
            entry = (-self._times[phrase], phrase)
            for end in range(1, len(phrase) + 1):
                insort(self._ranked[phrase[:end]], entry)

    def _take_out(self, phrase):
        if self._may_be_shown(phrase):
            entry = (-self._times[phrase], phrase)
            for end in range(1, len(phrase) + 1):
                ranked = self._ranked[phrase[:end]]
                del ranked[bisect_left(ranked, entry)]

    def _may_be_shown(self, phrase):
        return self._times.get(phrase, 0) > 0 and phrase not in self._blocked
