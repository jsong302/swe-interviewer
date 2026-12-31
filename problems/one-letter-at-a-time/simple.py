def chain(start, end, words):
    """Keeps the best whole chain found so far for every word, and tries to improve them until nothing changes."""
    best = {start: (1, [start])}
    changed = True
    while changed:
        changed = False
        for word in words:
            for before, (length, path) in list(best.items()):
                if sum(a != b for a, b in zip(before, word)) == 1:
                    found = (length + 1, path + [word])
                    if word not in best or found < best[word]:
                        best[word] = found
                        changed = True
    return best[end][1] if end in best else []
