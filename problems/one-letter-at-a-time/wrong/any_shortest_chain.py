# stage: 1
# Takes a word that is one step closer, but not the alphabetically first one.
from collections import defaultdict, deque


def chain(start, end, words):
    if end not in words:
        return []

    alike = defaultdict(list)  # word with one letter blanked out -> words that fit
    for word in {start, *words}:
        for i in range(len(word)):
            alike[word[:i] + "*" + word[i + 1 :]].append(word)

    def neighbours(word):
        for i in range(len(word)):
            yield from alike[word[:i] + "*" + word[i + 1 :]]

    steps = {end: 0}  # word -> fewest changes from there to `end`
    waiting = deque([end])
    while waiting and start not in steps:
        word = waiting.popleft()
        for neighbour in neighbours(word):
            if neighbour not in steps:
                steps[neighbour] = steps[word] + 1
                waiting.append(neighbour)
    if start not in steps:
        return []

    best = [start]
    while best[-1] != end:
        left = steps[best[-1]] - 1
        best.append(next(word for word in neighbours(best[-1]) if steps.get(word) == left))
    return best
