def merge(exchanges, arrivals):
    """After each row, checks every waiting message against every message that could still arrive."""
    arrived, passed = {}, []  # (exchange, number) -> sent
    highest = {(exchange, line): 0 for exchange in range(exchanges) for line in (0, 1)}
    for step, (exchange, line, number, sent) in enumerate(arrivals):
        arrived[exchange, number] = sent
        highest[exchange, line] = number
        possible = []  # the earliest place in time order of each message that can still arrive
        for e in range(exchanges):
            passed_by_both = min(highest[e, 0], highest[e, 1])
            # The lowest number still to come follows one that arrived, or one that both lines have passed.
            for n in {passed_by_both + 1} | {m + 1 for x, m in arrived if x == e and m > passed_by_both}:
                if (e, n) not in arrived:
                    lower = [at for (x, m), at in arrived.items() if x == e and m < n]
                    possible.append((max(lower, default=-1), e, n))
        if step == len(arrivals) - 1:
            possible = []
        done = {(e, n) for e, n, _ in passed}
        for sent_at, e, n in sorted((s, e, n) for (e, n), s in arrived.items() if (e, n) not in done):
            if all((sent_at, e, n) < other for other in possible):
                passed.append([e, n, step])
    return passed
