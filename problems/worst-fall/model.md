# Model answer

**One pass.** Go through the trades in order and remember the highest price so far. The worst fall that ends at a trade is that highest price minus the trade's own price. The answer is the largest of these. Highest minus lowest over the range is wrong, because the lowest price may come first.

**What makes ranges cheap.** For a stretch of trades, keep three facts: the highest price, the lowest price and the worst fall inside it. Two neighbouring stretches can then be joined. The worst fall of both together is the largest of the fall in the earlier one, the fall in the later one, and the earlier highest minus the later lowest. The worst fall alone would not be enough, because a fall can start in one stretch and end in the other.

**Which stretches to prepare.** Prepare blocks of 1, 2, 4, 8 trades and so on. Any range is made of at most two blocks of each size, so a question joins about 30 blocks instead of reading 100,000 trades. This is a segment tree. Storing only full blocks means that it can grow with the day, and a new trade completes one block on average.

**Corrections.** A trade belongs to one block of each size. Replace its entry, then rebuild those blocks from the smallest up. A cancelled trade becomes an empty stretch: a highest price below everything, a lowest price above everything, and no fall. Joining it changes nothing, so no other code needs to know about cancelled trades.

**Cost.** Recording is constant on average. Questions and corrections are O(log n). Memory is about twice the number of trades.

**Traps.**

- Joining in the wrong order. The blocks taken from the right end arrive from last to first, so they must be collected separately.
- Storing 0 as the price of a cancelled trade, which invents a huge fall.
- Building one summary per second and reading that whole second again after a correction. It works until the open, when one second holds 30,000 trades.
- Preparing answers for overlapping ranges in a fixed table. It suits a finished day, but one correction spoils a large part of it.
- Treating trades in the same second as if they had no order.

**What a strong candidate says.** "If I cut the range in two, what do I need from each half?" That question leads to the three facts, and the rest follows. They also mention a simpler choice, blocks of a few hundred trades, and can compare it honestly: less code, slower questions, and probably fine at a lower volume.
