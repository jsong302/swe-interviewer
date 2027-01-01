def gen(stage, rng):
    base = rng.choice((0, 0, 500, 99_990))
    width = rng.choice((2, 5, 10))
    many = rng.choice((3, 3, 1_000_000_000))
    calls, times, total = [], [], 0
    for _ in range(rng.randint(3, 14 if stage == 1 else 24)):
        r, time = rng.random(), base + rng.randint(0, width)
        if r < 0.4:
            if stage > 1 and rng.random() < 0.5:
                count = rng.randint(1, many)
                calls.append(["addMany", [time, count]])
                total += count
            else:
                calls.append(["add", [time]])
                total += 1
            times.append(time)
        elif stage > 1 and r < 0.6:
            calls.append(["remove", [rng.choice(times) if times and rng.random() < 0.8 else time]])
            total = max(0, total - 1)
        elif stage == 3 and r < 0.85:
            calls.append(["valueAt", [rng.choice((-1, 0, 1, total, total + 1, rng.randint(0, total + 1)))]])
        else:
            calls.append(["middle", []])
    return {"init": [], "calls": calls}


def large(stage, rng):
    if stage == 1:
        return None
    calls, times, total = [], [], 0

    def add():
        nonlocal total
        time, count = rng.randint(0, 100_000), rng.randint(1, 1_000_000_000)
        if rng.random() < 0.4:  # a single time, which `remove` can take away completely
            count = 1
        calls.append(["add", [time]] if count == 1 else ["addMany", [time, count]])
        times.append(time)
        total += count

    def remove():
        nonlocal total
        place = rng.randrange(len(times))
        times[place], times[-1] = times[-1], times[place]
        calls.append(["remove", [times.pop()]])
        total -= 1

    if stage == 2:  # the middle jumps between the ends of the range, with nothing in between
        calls += [["add", [0]], ["add", [100_000]]]
        for _ in range(8_000):
            calls += [["add", [100_000]], ["middle", []], ["add", [0]], ["middle", []]]
        total = 16_002
    for _ in range(45_000):
        add()
    for i in range(20_000):
        remove()
        if stage == 2:
            calls.append(["middle", []])
            add()
            calls.append(["middle", []])
        else:
            # From one end of the order to the other and back, so that no walk from the last answer is short.
            edge = total // 50
            calls += [["valueAt", [rng.randint(1, edge)]], ["valueAt", [total - rng.randint(0, edge)]]]
            calls.append(["valueAt", [rng.randint(1, edge if i % 2 else total)]])
    if stage == 3:
        calls.append(["middle", []])
    return {"init": [], "calls": calls}
