# stage: 1
# Counts the islands again from the beginning after every step.
def count_islands(rows, cols, cells):
    land, counts = set(), []
    for row, col in cells:
        land.add((row, col))
        seen, count = set(), 0
        for start in land:
            if start in seen:
                continue
            count += 1
            seen.add(start)
            todo = [start]
            while todo:
                r, c = todo.pop()
                for cell in ((r - 1, c), (r + 1, c), (r, (c - 1) % cols), (r, (c + 1) % cols)):
                    if cell in land and cell not in seen:
                        seen.add(cell)
                        todo.append(cell)
        counts.append(count)
    return counts
