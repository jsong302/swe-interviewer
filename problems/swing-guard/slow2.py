# stage: 1
# Remembers the highest and lowest, and looks back over the window only when one of them drops out.
def pauses(times, prices, window, limit, cooldown):
    paused, first, resume_at, high, low = [], 0, 0, None, None
    for i, now in enumerate(times):
        if now < resume_at:
            first = i + 1
            continue
        price = prices[i]
        rescan = high is None
        while first < i and times[first + 1] <= now - window:
            rescan = rescan or prices[first] in (high, low)
            first += 1
        if rescan:
            seen = prices[first : i + 1]
            high, low = max(seen), min(seen)
        else:
            high, low = max(high, price), min(low, price)
        if high - low >= limit:
            paused.append(now)
            first, resume_at, high, low = i + 1, now + cooldown, None, None
    return paused
