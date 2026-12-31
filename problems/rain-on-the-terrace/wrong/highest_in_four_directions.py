# stage: 1
# Looks along the row and the column only, so it misses a way out round a corner.
def held_water(heights, drains):
    rows, cols = len(heights), len(heights[0])
    drained = {(r, c) for r, c in drains}

    def highest(r, c, dr, dc):
        top = 0
        while 0 <= r < rows and 0 <= c < cols:
            top = max(top, heights[r][c])
            if (r, c) in drained:
                break
            r, c = r + dr, c + dc
        return top

    return sum(
        min(highest(r, c, dr, dc) for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))) - heights[r][c]
        for r in range(rows)
        for c in range(cols)
    )
