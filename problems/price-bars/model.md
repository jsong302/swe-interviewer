# Model answer

**The idea.** A bar needs four trades and one sum. The sum is easy to correct when a trade goes. For the four trades, somebody must know who comes next, so keep the trades of each slot in order. One order is by time and then arrival, and its two ends are the open and the close. The other is by price, and its two ends are the low and the high. A map from id to trade tells `cancel` where to look.

**Late trades.** A late trade needs no special case, because the order by time puts it where it belongs. The order of arrival is a running number that each trade gets. It decides between equal times.

**Longer periods.** Two neighbouring bars can be joined into one: the open of the first, the higher high, the lower low, the close of the second, and both volumes. An empty stretch joined with anything gives the other one. So prepare bars for pairs of slots, for pairs of these pairs, and so on, which forms a tree with one bar at the top. Empty slots fill the number of slots up to a power of two. A trade changes the bar of its slot and the bars above it, about 15 for 20,000 slots. Any period can be put together from at most two prepared bars on each level.

**Why the order matters.** The open and the close depend on which part is earlier. The parts of a period are found from both ends, so collect the left ones and the right ones separately, and join them at the end.

**Traps**

- Treating the last arrival as the close when it was only late.
- Correcting the volume after a cancel but not the high and the low.
- Keeping prices in a set, so that two trades with the same price become one.
- Starting the low at 0, or using zeros for an empty slot.
- A total volume that does not fit into 32 bits.

**Cost.** For n trades in a slot and s slots, a trade or a cancel is O(log n + log s) in Java and C++. In all three languages, `bar` is O(1), `period` is O(log s), and memory is O(trades + s).

The Python version uses four heaps for each slot, because the standard library has no sorted set. A cancelled trade stays in a heap until it reaches the top. With h entries in a heap, cancelled trades included, a trade or a cancel is O(log h + log s) on average. One call may clear many entries.

**Out loud.** A strong candidate says at the start of stage 2 that removing is harder than adding. In stage 3 they first give the cost of the plain loop over all slots, then compare alternatives. Fixed groups of about 140 slots are simpler. Running totals work for the volume, but the high and the low cannot be subtracted.
