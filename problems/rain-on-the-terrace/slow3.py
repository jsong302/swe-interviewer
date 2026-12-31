# stage: 1
# Walks inwards in any order, and goes back to a tile whenever its level turns out to be lower.
from collections import deque


def held_water(heights, drains):
    rows, cols = len(heights), len(heights[0])
    level = {(r, c): heights[r][c] for r in range(rows) for c in range(cols) if r in (0, rows - 1) or c in (0, cols - 1)}
    level |= {(r, c): heights[r][c] for r, c in drains}
    waiting = deque(level)
    while waiting:
        r, c = waiting.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < rows and 0 <= nc < cols:
                new = max(level[r, c], heights[nr][nc])
                if (nr, nc) not in level or new < level[nr, nc]:
                    level[nr, nc] = new
                    waiting.append((nr, nc))
    return sum(level.values()) - sum(map(sum, heights))
