# stage: 1
from heapq import heappop, heappush


def settle(thresholds, links, updates):
    readers = [[] for _ in thresholds]
    for source, target, weight in links:
        readers[source].append((target, weight))
    order = sources_first(readers)
    rank = [0] * len(order)
    for place, node in enumerate(order):
        rank[node] = place

    value = [0] * len(order)  # always up to date with what the sources have published
    published = [0] * len(order)
    for source, new_value in updates:
        value[source] = new_value
        to_decide = [rank[source]]
        while to_decide:
            node = order[heappop(to_decide)]
            change = value[node] - published[node]
            # A node may be queued twice. The second time its change is 0, below any threshold.
            if abs(change) < thresholds[node]:
                value[node] = published[node]
                continue
            published[node] = value[node]
            for target, weight in readers[node]:
                value[target] += weight * change
                heappush(to_decide, rank[target])
    return published


def sources_first(readers):
    """Every node, each one after all the nodes that feed it."""
    waiting_for = [0] * len(readers)
    for targets in readers:
        for target, _ in targets:
            waiting_for[target] += 1
    order = [node for node, count in enumerate(waiting_for) if count == 0]
    for node in order:  # grows while we walk it
        for target, _ in readers[node]:
            waiting_for[target] -= 1
            if waiting_for[target] == 0:
                order.append(target)
    return order
