def held_water(heights, drains):
    """Raises the level at each tile until the water there would find a way out."""
    rows, cols = len(heights), len(heights[0])
    all_heights = sorted({h for row in heights for h in row})
    drained = {tuple(d) for d in drains}

    def runs_out(row, col, level):
        """Whether water standing just above `level` at this tile reaches an exit."""
        seen, todo = {(row, col)}, [(row, col)]
        while todo:
            r, c = todo.pop()
            if (r, c) in drained or r in (0, rows - 1) or c in (0, cols - 1):
                return True
            for tile in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if tile not in seen and heights[tile[0]][tile[1]] <= level:
                    seen.add(tile)
                    todo.append(tile)
        return False

    total = 0
    for r in range(rows):
        for c in range(cols):
            total += next(h for h in all_heights if h >= heights[r][c] and runs_out(r, c, h)) - heights[r][c]
    return total
