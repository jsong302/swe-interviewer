# stage: 1
# Lowers the level of every tile to what its neighbours allow, again and again, until nothing changes.
def held_water(heights, drains):
    rows, cols = len(heights), len(heights[0])
    level = [[10**9] * cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if r in (0, rows - 1) or c in (0, cols - 1):
                level[r][c] = heights[r][c]
    for r, c in drains:
        level[r][c] = heights[r][c]
    changed = True
    while changed:
        changed = False
        for r in range(1, rows - 1):
            for c in range(1, cols - 1):
                lowest = min(level[r - 1][c], level[r + 1][c], level[r][c - 1], level[r][c + 1])
                new = max(heights[r][c], lowest)
                if new < level[r][c]:
                    level[r][c] = new
                    changed = True
    return sum(map(sum, level)) - sum(map(sum, heights))
