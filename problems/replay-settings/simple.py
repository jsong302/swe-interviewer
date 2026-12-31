def run(settings, blocks, fails):
    # Work on full copies: go in and note each state, then come out block by block.
    now, stack = dict(settings), []
    for changes, written in blocks:
        stack.append((dict(now), changes))
        now = {**now, **changes, **written}
    inside = dict(now)
    for old, changes in reversed(stack):
        now = {k: v for k, v in now.items() if k not in changes}
        now |= {k: old[k] for k in changes if k in old}
    return {"inside": inside, "outcome": "failed" if fails else "finished", "after": now}
