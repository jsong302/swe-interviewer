# stage: 1
# A rotating queue: a new order goes behind the order that was served last, not behind the newest.
from collections import deque


def fills(kinds, values):
    queue, left, filled = deque(), [], []
    for kind, value in zip(kinds, values):
        if kind == "ORDER":
            queue.append(len(left))
            left.append(value)
            filled.append(0)
        elif kind == "CANCEL":
            if left[value - 1]:
                left[value - 1] = 0
                queue.remove(value - 1)
        else:
            while value and queue:
                i = queue.popleft()
                left[i] -= 1
                filled[i] += 1
                value -= 1
                if left[i]:
                    queue.append(i)
    return filled
