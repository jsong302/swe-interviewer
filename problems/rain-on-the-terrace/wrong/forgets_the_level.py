# stage: 1
# Goes on with the height of the next tile, not with the level of the water that stands on it.
from heapq import heapify, heappop, heappush


def held_water(heights, drains):
    rows, cols = len(heights), len(heights[0])
    exits = {(r, c) for r in range(rows) for c in range(cols) if r in (0, rows - 1) or c in (0, cols - 1)}
    exits |= {(r, c) for r, c in drains}
    settled = set(exits)
    border = [(heights[r][c], r, c) for r, c in exits]
    heapify(border)
    water = 0
    while border:
        level, r, c = heappop(border)
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in settled:
                settled.add((nr, nc))
                water += max(0, level - heights[nr][nc])
                heappush(border, (heights[nr][nc], nr, nc))
    return water
