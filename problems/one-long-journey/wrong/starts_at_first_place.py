# stage: 1
# Always starts at the first place in the alphabet that has a ticket.
from collections import Counter, defaultdict


def journey(tickets):
    if not tickets:
        return []
    onward = defaultdict(list)  # place -> where its unused tickets lead, the first in the alphabet at the end
    surplus = Counter()  # place -> tickets from it minus tickets to it
    for start, end in tickets:
        onward[start].append(end)
        surplus[start] += 1
        surplus[end] -= 1
    for ends in onward.values():
        ends.sort(reverse=True)

    starts = [place for place, extra in surplus.items() if extra > 0]
    if len(starts) > 1 or any(extra > 1 for extra in surplus.values()):
        return []

    path = [min(onward)]
    finished = []  # the journey from its end: places that nothing more leads away from
    while path:
        ends = onward[path[-1]]
        if ends:
            path.append(ends.pop())
        else:
            finished.append(path.pop())
    finished.reverse()
    return finished if len(finished) == len(tickets) + 1 else []
