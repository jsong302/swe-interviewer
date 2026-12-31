# stage: 1
# Sorts the waiting messages again after each row and looks at every one of them.
def merge(exchanges, arrivals):
    delivered = [[0, 0] for _ in range(exchanges)]
    arrived = [{} for _ in range(exchanges)]
    missing, latest = [1] * exchanges, [0] * exchanges
    waiting, stream = [], []
    for step, (exchange, line, number, sent) in enumerate(arrivals):
        delivered[exchange][line] = number
        if number not in arrived[exchange]:
            arrived[exchange][number] = sent
            waiting.append((sent, exchange, number))
        while missing[exchange] in arrived[exchange] or missing[exchange] <= min(delivered[exchange]):
            latest[exchange] = arrived[exchange].get(missing[exchange], latest[exchange])
            missing[exchange] += 1

        limit = min(zip(latest, range(exchanges), missing))
        if step == len(arrivals) - 1:
            limit = (float("inf"), 0, 0)
        stream += [[e, n, step] for s, e, n in sorted(waiting) if (s, e, n) < limit]
        waiting = [message for message in waiting if message >= limit]
    return stream
