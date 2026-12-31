# stage: 1
# Goes through every shortest chain, one after another, and keeps the alphabetically first.
from collections import defaultdict, deque


def chain(start, end, words):
    alike = defaultdict(list)
    for word in {start, *words}:
        for i in range(len(word)):
            alike[word[:i] + "*" + word[i + 1 :]].append(word)

    def neighbours(word):
        for i in range(len(word)):
            yield from alike[word[:i] + "*" + word[i + 1 :]]

    if end not in words:
        return []
    steps, waiting = {end: 0}, deque([end])
    while waiting:
        word = waiting.popleft()
        for neighbour in neighbours(word):
            if neighbour not in steps:
                steps[neighbour] = steps[word] + 1
                waiting.append(neighbour)
    if start not in steps:
        return []

    best, path = None, [start]
    open_choices = [[w for w in neighbours(start) if steps[w] == steps[start] - 1]]
    while open_choices:
        if not open_choices[-1]:
            open_choices.pop()
            path.pop()
            continue
        word = open_choices[-1].pop()
        path.append(word)
        if word == end and (best is None or path < best):
            best = path[:]
        open_choices.append([w for w in neighbours(word) if steps[w] == steps[word] - 1])
    return best
