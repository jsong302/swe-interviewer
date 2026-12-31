# stage: 1
# For each tile on its own, looks for the way out whose highest tile is lowest.
from heapq import heappop, heappush


def held_water(heights, drains):
    rows, cols = len(heights), len(heights[0])
    drained = {(r, c) for r, c in drains}

    def level_at(row, col):
        seen, border = {(row, col)}, [(heights[row][col], row, col)]
        while True:
            level, r, c = heappop(border)
            if (r, c) in drained or r in (0, rows - 1) or c in (0, cols - 1):
                return level
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if (nr, nc) not in seen:
                    seen.add((nr, nc))
                    heappush(border, (max(level, heights[nr][nc]), nr, nc))

    return sum(level_at(r, c) - heights[r][c] for r in range(rows) for c in range(cols))
