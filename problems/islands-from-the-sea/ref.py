def count_islands(rows, cols, cells):
    parent = {}  # land cell -> another cell of the same island, or itself for the cell that stands for the island
    size = {}  # cell that stands for an island -> number of cells

    def island_of(cell):
        while parent[cell] != cell:
            parent[cell] = parent[parent[cell]]  # shorten the way for the next search
            cell = parent[cell]
        return cell

    count, counts = 0, []
    for row, col in cells:
        cell = (row, col)
        if cell not in parent:
            parent[cell], size[cell] = cell, 1
            count += 1
            for neighbour in ((row - 1, col), (row + 1, col), (row, (col - 1) % cols), (row, (col + 1) % cols)):
                if neighbour not in parent:
                    continue
                small, large = island_of(cell), island_of(neighbour)
                if small != large:
                    if size[small] > size[large]:
                        small, large = large, small
                    parent[small] = large
                    size[large] += size[small]
                    count -= 1
        counts.append(count)
    return counts
