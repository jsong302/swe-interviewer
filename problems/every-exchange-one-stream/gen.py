def gen(stage, rng):
    exchanges = rng.randint(1, 3)
    most = rng.choice((2, 4, 6))
    lost = rng.choice((0.1, 0.3))
    lag = rng.choice((1, 4, 12))
    rows = []
    for exchange in range(exchanges):
        sent = rng.randint(1, 6)
        behind = [rng.randint(0, lag), rng.randint(0, lag)]  # when each line delivered its latest message
        for number in range(1, rng.randint(0, most) + 1):
            for line in (0, 1):
                if rng.random() >= lost:
                    behind[line] = max(behind[line], sent + rng.randint(0, lag))
                    rows.append((behind[line], rng.random(), exchange, line, number, sent))
            sent += rng.choice((0, 0, 1, 2, 5))
    if rng.random() < 0.15:  # the same picture over a whole day
        rows = [(*row[:5], row[5] * 2_400_000_000) for row in rows]
    return {"args": [exchanges, in_order(rows)]}


def in_order(rows):
    """By arrival. Rows of one line that arrive together keep their order."""
    slot = {}
    for at, tie, exchange, line, number, _ in rows:
        slot[exchange, line, at] = min(tie, slot.get((exchange, line, at), 1))
    rows.sort(key=lambda row: (row[0], slot[row[2], row[3], row[0]], row[2], row[3], row[4]))
    return [list(row[2:]) for row in rows]


def large(stage, rng):
    exchanges, day, count = 16, 86_400_000_000, 4_400
    rows = []
    for exchange in range(exchanges):
        sent = sorted(rng.randrange(1, day // 100) * 100 for _ in range(count))
        sent[-1] = day
        behind = [0, 0]
        for number, at in enumerate(sent, 1):
            if exchange == 12 and number > count - 10:  # both lines lose a very large part of the day
                number += 200_000 - count
            for line in (0, 1):
                if rng.random() < 0.08:
                    continue
                delay = rng.randint(50, 500)
                if exchange == 7:  # both lines start very late, so that everybody waits
                    delay += int(max(0, 0.9 * day - at))
                elif exchange == 3 and line == 1:
                    delay += day // 10
                behind[line] = max(behind[line], at + delay)
                rows.append((behind[line], rng.random(), exchange, line, number, at))
    return {"args": [exchanges, in_order(rows[:130_000])]}
