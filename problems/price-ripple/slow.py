# stage: 1
# Visits the whole network, sources first, for every update.
def settle(thresholds, links, updates):
    n = len(thresholds)
    readers, waiting = [[] for _ in range(n)], [0] * n
    for s, t, w in links:
        readers[s].append((t, w))
        waiting[t] += 1
    order = [i for i in range(n) if not waiting[i]]
    for node in order:
        for t, _ in readers[node]:
            waiting[t] -= 1
            if not waiting[t]:
                order.append(t)
    value, published = [0] * n, [0] * n
    for source, new_value in updates:
        value[source] = new_value
        for node in order:
            change = value[node] - published[node]
            if abs(change) >= thresholds[node]:
                published[node] = value[node]
                for t, w in readers[node]:
                    value[t] += w * change
    return published
