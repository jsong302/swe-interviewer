# stage: 1
# Before each ride, checks that all the tickets left can still be used from the place it leads to.
from collections import Counter, defaultdict


def journey(tickets):
    if not tickets:
        return []
    onward, surplus = defaultdict(list), Counter()
    for start, end in tickets:
        onward[start].append(end)
        surplus[start] += 1
        surplus[end] -= 1
    for ends in onward.values():
        ends.sort()
    starts = [place for place, extra in surplus.items() if extra > 0]
    if len(starts) > 1 or any(extra > 1 for extra in surplus.values()):
        return []
    here = starts[0] if starts else min(onward)

    def all_in_reach(place):
        seen, waiting = {place}, [place]
        while waiting:
            for end in onward[waiting.pop()]:
                if end not in seen:
                    seen.add(end)
                    waiting.append(end)
        return all(start in seen for start in list(onward) if onward[start])

    route = [here]
    if not all_in_reach(here):
        return []
    for _ in tickets:
        for i, end in enumerate(onward[here]):
            if i and end == onward[here][i - 1]:
                continue
            onward[here].pop(i)
            if all_in_reach(end):
                here = end
                break
            onward[here].insert(i, end)
        route.append(here)
    return route
