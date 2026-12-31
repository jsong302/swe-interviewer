# Model answer

**The idea.** Describe the row by its blocks and its gaps, where a gap is the longest stretch of free cells between two blocks. A map from first cell to size holds the blocks. The gaps can be found by their first cell and by the cell where they end.

**Giving back.** A returned block may touch a gap on its left, on its right, on both sides or on neither. Close those gaps and open one new gap that covers everything. If this is done on every change, two gaps never touch, so a request that fits into the free cells of one place always finds a single gap there.

**Taking.** The lowest place of `size` free cells is always the first cell of a gap. The hard part is to skip the short gaps. A block has at most 64 cells, so keep one ordered collection of gap starts for each length from 1 to 63, and one more for all gaps of 64 cells or longer. Look at the smallest start in every collection that is long enough, and use the lowest. That is at most 64 looks, however many gaps there are.

**Changing the size.** Treat the block and the gap behind it as one stretch. If the new size fits, the block keeps its start and the rest of the stretch becomes the gap. Otherwise call `take` first and `giveBack` after it. In the other order, the search could use the old cells, and a failed move would have lost the block.

**Traps**

- Using the best fitting gap. The rule is the lowest place, and a longer gap may begin earlier.
- Joining a returned block with only one neighbour.
- Leaving a gap of length 0 after an exact fit.
- Treating a cell in the middle of a block as its start.
- Making a block smaller and leaving its freed cells apart from the gap behind them.

**Cost.** With g gaps, `take` looks at 64 collections at most, and every change of a collection is O(log g). So all calls are O(64 + log g). There is at most one gap more than there are blocks, so memory is O(blocks). Java and C++ do this with sorted sets.

Python has no sorted set, so that version uses heaps and leaves old starts in them until they reach the top. Let h be the number of heap entries, old ones included. A change costs O(log h) on average, but a single call may have to remove many old entries. Memory is O(blocks + h).

**Out loud.** A strong candidate asks about the limits before choosing, and notices that 64 is small. They say that without this limit they would use a balanced tree of gaps in row order, where each node also knows the longest gap below it. That gives O(log g) for any size. They mention that a request can fail although enough cells are free in total.
