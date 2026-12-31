# stage: 1
def fills(kinds, values):
    left, filled, last = [], [], -1  # lots still wanted and lots filled, by order
    for kind, value in zip(kinds, values):
        if kind == "ORDER":
            left.append(value)
            filled.append(0)
        elif kind == "CANCEL":
            left[value - 1] = 0
        else:
            last = -1
            for _ in range(value):
                waiting = [i for i, lots in enumerate(left) if lots]
                if not waiting:
                    break
                last = next((i for i in waiting if i > last), waiting[0])
                left[last] -= 1
                filled[last] += 1
    return filled
