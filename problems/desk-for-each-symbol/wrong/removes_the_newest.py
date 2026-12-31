# stage: 1
# Takes the last rule of the pattern away, whichever rule was named.
from collections import defaultdict


def desks(lines):
    desk_of = {}  # live rules only: id -> desk
    ids_by_pattern = defaultdict(list)  # in the order they were added; ended rules leave when they come to the top

    def desk_for(symbol):
        shorter = (symbol[:length] + "*" for length in range(len(symbol), -1, -1))
        for pattern in (symbol, *shorter):  # the most specific first
            ids = ids_by_pattern.get(pattern, [])
            if ids:
                return desk_of[ids[-1]]
        return "-"

    answers = []
    for line in lines:
        match line.split(" "):
            case ["ADD", rule, pattern, desk]:
                desk_of[rule] = desk
                ids_by_pattern[pattern].append(rule)
            case ["REMOVE", rule]:
                pattern = next(p for p, ids in ids_by_pattern.items() if rule in ids)
                ids_by_pattern[pattern].pop()
            case ["ASK", symbol]:
                answers.append(desk_for(symbol))
    return answers
