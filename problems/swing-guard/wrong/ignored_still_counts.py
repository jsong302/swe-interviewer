# stage: 1
def pauses(times, prices, window, limit, cooldown):
    paused, first, resume_at = [], 0, 0
    for i, now in enumerate(times):
        if now < resume_at:
            first = i
            continue
        seen = [prices[j] for j in range(first, i + 1) if j == i or times[j + 1] > now - window]
        if max(seen) - min(seen) >= limit:
            paused.append(now)
            first, resume_at = i + 1, now + cooldown
    return paused
