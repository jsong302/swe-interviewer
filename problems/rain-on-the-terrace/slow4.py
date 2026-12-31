# stage: 1
# Looks through the whole list of drains for every tile.
from heapq import heapify, heappop, heappush


def held_water(heights, drains):
    rows, cols = len(heights), len(heights[0])
    # Water leaves over the outer edge and through the drains, so the level there is the height of the tile.
    exits = {(r, c) for r in range(rows) for c in (0, cols - 1)}
    exits |= {(r, c) for r in (0, rows - 1) for c in range(cols)}
    exits |= {(r, c) for r in range(rows) for c in range(cols) if [r, c] in drains}

    settled = [[False] * cols for _ in range(rows)]
    border = []  # (water level, row, column) of settled tiles whose neighbours are still to be looked at
    for r, c in exits:
        settled[r][c] = True
        border.append((heights[r][c], r, c))
    heapify(border)

    water = 0
    while border:
        level, r, c = heappop(border)
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < rows and 0 <= nc < cols and not settled[nr][nc]:
                settled[nr][nc] = True
                height = heights[nr][nc]
                if height < level:
                    water += level - height
                    height = level
                heappush(border, (height, nr, nc))
    return water
