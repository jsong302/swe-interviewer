# stage: 1
# Searches in depth and always tries the alphabetically first word next, so the chain may be longer than needed.
def chain(start, end, words):
    seen, path = {start}, [start]
    while path and path[-1] != end:
        close = [w for w in words if w not in seen and sum(a != b for a, b in zip(path[-1], w)) == 1]
        if end in close:
            path.append(end)
        elif close:
            seen.add(min(close))
            path.append(min(close))
        else:
            path.pop()
    return path
