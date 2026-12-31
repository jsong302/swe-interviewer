# stage: 1
# Lets each island point to the next one it joins, and never shortens the way.
def count_islands(rows, cols, cells):
    parent, count, counts = {}, 0, []

    def island_of(cell):
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    for row, col in cells:
        cell = (row, col)
        if cell not in parent:
            parent[cell] = cell
            count += 1
            for neighbour in ((row - 1, col), (row + 1, col), (row, (col - 1) % cols), (row, (col + 1) % cols)):
                if neighbour in parent:
                    here, there = island_of(cell), island_of(neighbour)
                    if here != there:
                        parent[there] = here
                        count -= 1
        counts.append(count)
    return counts
