# stage: 1
# Looks back over the whole window for every price.
def pauses(times, prices, window, limit, cooldown):
    paused, first, resume_at = [], 0, 0
    for i, now in enumerate(times):
        if now < resume_at:
            first = i + 1
            continue
        while first < i and times[first + 1] <= now - window:
            first += 1
        seen = prices[first : i + 1]
        if max(seen) - min(seen) >= limit:
            paused.append(now)
            first, resume_at = i + 1, now + cooldown
    return paused
