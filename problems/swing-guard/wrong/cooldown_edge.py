# stage: 1
from collections import deque


def pauses(times, prices, window, limit, cooldown):
    highs, lows = deque(), deque()  # positions in `prices`: highs has falling prices, lows rising ones
    paused, resume_at = [], 0
    for i, (now, price) in enumerate(zip(times, prices)):
        if paused and now <= resume_at:
            continue
        # A price is out of reach once the one after it was already in force when the window opened.
        for extremes in (highs, lows):
            while extremes and times[extremes[0] + 1] <= now - window:
                extremes.popleft()
        while highs and prices[highs[-1]] <= price:
            highs.pop()
        while lows and prices[lows[-1]] >= price:
            lows.pop()
        highs.append(i)
        lows.append(i)
        if prices[highs[0]] - prices[lows[0]] >= limit:
            paused.append(now)
            highs.clear()
            lows.clear()
            resume_at = now + cooldown
    return paused
