# stage: 1
from collections import defaultdict


def desks(lines):
    desk_of = {}  # live rules only: id -> desk
    ids_by_pattern = defaultdict(list)  # in the order they were added; ended rules leave when they come to the top

    def desk_for(symbol):
        shorter = (symbol[:length] + "*" for length in range(len(symbol), -1, -1))
        for pattern in (symbol, *shorter):  # the most specific first
            ids = ids_by_pattern.get(pattern, [])
            while ids and ids[-1] not in desk_of:
                ids.pop()
            if ids:
                return desk_of[ids[-1]]
        return "-"

    answers = []
    for line in lines:
        match line.split(" "):
            case ["ADD", rule, pattern, desk]:
                pattern = "".join(c for c in pattern if c.isalpha() or c == "*")
                desk_of[rule] = desk
                ids_by_pattern[pattern].append(rule)
            case ["REMOVE", rule]:
                del desk_of[rule]
            case ["ASK", symbol]:
                answers.append(desk_for("".join(filter(str.isalpha, symbol))))
    return answers
