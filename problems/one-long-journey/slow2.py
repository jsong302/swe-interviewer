# stage: 1
# Always takes the first place in the alphabet, and goes back a step when it gets stuck.
from collections import Counter


def journey(tickets):
    if not tickets:
        return []
    ends = {}
    for start, end in sorted(tickets):
        if end not in ends.setdefault(start, []):
            ends[start].append(end)
    unused = Counter(map(tuple, tickets))
    surplus = Counter(start for start, _ in tickets)
    surplus.subtract(Counter(end for _, end in tickets))
    if sum(extra for extra in surplus.values() if extra > 0) > 1:
        return []
    route = [next((place for place, extra in surplus.items() if extra > 0), min(ends))]
    tried = [0]  # for each place on the route, how many onward places were tried
    while route:
        if len(route) == len(tickets) + 1:
            return route
        here, choices = route[-1], ends.get(route[-1], [])
        while tried[-1] < len(choices) and not unused[here, choices[tried[-1]]]:
            tried[-1] += 1
        if tried[-1] < len(choices):
            end = choices[tried[-1]]
            tried[-1] += 1
            unused[here, end] -= 1
            route.append(end)
            tried.append(0)
        else:
            route.pop()
            tried.pop()
            if route:
                unused[route[-1], here] += 1
    return []
