# Model answer

**The idea.** Water on a tile rises until it finds a way out. A way out is a route to the outer edge or to a drain, and
the water has to get over the highest tile on it. So the level at a tile is the smallest such height over all
routes. Work from the exits inwards instead of from each tile outwards. At an exit the level is known: it is the height of the tile.
Then always take the known tile with the lowest level and settle its neighbours. A neighbour's level is that level or its own height,
whichever is higher.

**Why it is right.** When a tile is settled, it is reached from the lowest level still on the border between known and unknown.
Any other route from this tile to an exit must cross that border somewhere, at a level that is at least as high. So no other route can be
better, and the level never has to be corrected.

**Drains.** A drain is just another exit. It starts with its own height, like a tile on the edge. Nothing else changes.
Water next to a drain may still stand as high as the tile with the drain, because the drain does not lower that tile.

**Cost.** For `n` tiles, each enters the heap once and leaves it once: `n log n` time and `n` extra memory.

**Traps**

- Taking the lowest of the highest tiles to the left, right, above and below. That is right for a single row. In a grid, water also
  finds its way round corners, so this gives too much.
- Carrying on with the height of the neighbour instead of its water level. Then the water behind a deep tile seems to run out into it.
- Going inwards in order of distance instead of level. The first route to reach a tile is not always the lowest one.
- Repeating passes over the whole grid until nothing changes. This is correct and short, but a long winding way out can take
  thousands of passes.
- Settling a tile too early and going back whenever its level turns out lower. A large pool may then be corrected hundreds of times.
- The total. One tile can hold a billion units, so the sum needs 64 bits, even though each height and each level fits in 32.
- Grids with one or two rows or columns. Every tile is on the edge, and the answer is 0.

**Worth saying out loud.** "This is a shortest route search from many starting points at once, where the length of a route is its
highest tile instead of a sum. Another way is to sort all tiles by height and join them into pools as the level rises. It has the same
cost, but it needs more code to keep track of how many tiles each pool holds. I would mention it and choose the first."
