# stage: 1
# Skips whole rounds, but forgets that the turn is then with whoever comes after the last order served.
def fills(kinds, values):
    left, filled = {}, []
    waiting, at = [], 0  # open orders by arrival, and whose turn is next
    for kind, value in zip(kinds, values):
        if kind == "ORDER":
            left[len(filled)] = value
            waiting.append(len(filled))
            filled.append(0)
        elif kind == "CANCEL":
            if value - 1 in left:
                del left[value - 1]
                place = waiting.index(value - 1)
                waiting.pop(place)
                at -= place < at
        else:
            while value and waiting:
                rounds = min(value // len(waiting), min(left.values()) - 1) if value >= len(waiting) else 0
                if rounds:
                    for i in waiting:
                        left[i] -= rounds
                        filled[i] += rounds
                    value -= rounds * len(waiting)
                for _ in range(min(value, len(waiting))):
                    at = 0 if at >= len(waiting) else at
                    i = waiting[at]
                    left[i] -= 1
                    filled[i] += 1
                    value -= 1
                    if left[i]:
                        at += 1
                    else:
                        del left[i]
                        waiting.pop(at)
    return filled
