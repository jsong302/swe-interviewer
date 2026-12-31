# Model answer

**The idea.** Land only ever grows, so islands are only ever joined, never split. A new cell first counts as an island of its own. Then look at its four neighbours. For each one that is land, ask whether it
belongs to the same island as the new cell. If not, join the two and take one off the count.

**Knowing the island of a cell.** Each island has one cell that stands for it. Every other cell points to another cell of its island, and following
the pointers leads to the one that stands for all. To join two islands, let the smaller one point to the larger one. While following pointers, make each
cell on the way skip one step, so the next search is shorter.

**Why the count is right.** After the first join, a second neighbour from the same island gives the same answer to "which island?", so nothing is
taken off twice. This matters when a cell closes a ring or fills a corner.

**The map.** A grid of 1,000,000,000 by 1,000,000,000 cells cannot be stored. Only the land is kept, in a hash map, and there are at most
100,000 land cells. The round world needs one change: the column on the left of column 0 is the last one. With one column a cell is its own
neighbour, and with two columns the left and right neighbours are the same cell. Both cases need no extra code, because joining an
island to itself does nothing.

**Cost.** Each step looks at four neighbours and makes at most four joins. With both improvements above, the cost of a join is so close to constant that
it makes no practical difference. The working memory grows with the number of different
land cells in Python. The Java and C++ answers reserve room for one cell for each step at the start. The result has one entry for each step.

**Traps**

- Taking one off for each neighbour that is land, instead of for each separate island.
- A cell that comes up again. The count stays, but the result still needs an entry.
- `row * cols + col` in 32 bits. On a large map, two far cells then share a number. In Java, one of the two factors must be made `long` before
  the multiplication.
- Counting all islands again after each step, or giving every cell of one island a new label when two meet. The second is fine if the smaller island
  always changes, but it is very slow if a large island keeps changing because one cell was added.

**Worth saying out loud.** "If land could also sink back into the sea, this would not work, because a joined island cannot be taken apart again. If all
the changes were known in advance and cells only sank, I would read the list backwards. For a mix of both I would need another structure."
