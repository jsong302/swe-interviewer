# stage: 1
# Joins the first and the last row as well.
def count_islands(rows, cols, cells):
    parent = {}

    def island_of(cell):
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]
            cell = parent[cell]
        return cell

    count, counts = 0, []
    for row, col in cells:
        if (row, col) not in parent:
            parent[row, col] = (row, col)
            count += 1
            for neighbour in (((row - 1) % rows, col), ((row + 1) % rows, col), (row, (col - 1) % cols), (row, (col + 1) % cols)):
                if neighbour in parent:
                    a, b = island_of((row, col)), island_of(neighbour)
                    if a != b:
                        parent[a] = b
                        count -= 1
        counts.append(count)
    return counts
