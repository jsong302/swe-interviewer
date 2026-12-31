# stage: 1
# Visits only the nodes affected, but adds up all the links into each of them again.
from heapq import heappop, heappush


def settle(thresholds, links, updates):
    n = len(thresholds)
    readers, into = [[] for _ in range(n)], [[] for _ in range(n)]
    for s, t, w in links:
        readers[s].append(t)
        into[t].append((s, w))
    waiting = [len(x) for x in into]
    order = [i for i in range(n) if not waiting[i]]
    for node in order:
        for t in readers[node]:
            waiting[t] -= 1
            if not waiting[t]:
                order.append(t)
    rank = {node: i for i, node in enumerate(order)}
    published = [0] * n
    for source, new_value in updates:
        heap, queued = [rank[source]], {source}
        while heap:
            node = order[heappop(heap)]
            value = sum(w * published[s] for s, w in into[node]) if into[node] else new_value
            if abs(value - published[node]) >= thresholds[node]:
                published[node] = value
                for t in readers[node]:
                    if t not in queued:
                        queued.add(t)
                        heappush(heap, rank[t])
    return published
