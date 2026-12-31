# stage: 1
# Takes one off for every neighbour that is land, even when two of them are the same island.
def count_islands(rows, cols, cells):
    land, count, counts = set(), 0, []
    for row, col in cells:
        if (row, col) not in land:
            around = {(row - 1, col), (row + 1, col), (row, (col - 1) % cols), (row, (col + 1) % cols)}
            count += 1 - len(around & land)
            land.add((row, col))
        counts.append(count)
    return counts
