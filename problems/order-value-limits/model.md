# Model answer

**The idea.** There are two copies of the same question: how much value was accepted in the last `window` ms, for one trader and for the whole firm. Write that once, as a small class with a limit, and use it twice. An order passes only if both say yes, and only then is it recorded in both.

**Making the decision fast.** Orders arrive in time order, so they also expire in time order. Keep the accepted orders oldest first, with the value in use. On each call, drop what has expired from the front and then compare one number with the limit. Each order is added once and dropped once, so a call is O(1) on average, however long the window is.

**The earliest time.** The value in use only falls when old orders expire. The question is therefore which order has to go before the new one fits. Walking from the front answers it, but costs up to the whole window on each call. Store a running total beside each order instead, meaning everything accepted up to and including that order. These totals always rise, so a binary search finds the first order whose departure frees enough. The answer is that order's time plus the window. The later of the two answers, trader and firm, is the right one, because room that has opened stays open when nothing new is accepted.

A `deque` in Python and an `ArrayDeque` in Java have no fast access to the middle. Those two references use plain arrays with a moving start, and now and then drop the dead part. A C++ `std::deque` does have fast access to the middle, so it can be searched directly.

**Traps**

- Recording the trader's part before the firm's limit is checked, and leaving it there when the firm refuses.
- An order accepted at `t` stops counting at exactly `t + window`, and a sum equal to the limit is allowed. Both are easy to get wrong by one.
- Expiring one order per call instead of all that are due.
- Totals overflow `int` in Java. Use `long`.
- Searching for a value above the limit. No wait helps, so answer -1 first.

**Cost.** `submit` is O(1) on average, with an occasional longer call when many orders expire together. `earliest` is O(log n). Memory is two entries per accepted order in the window.

**Out loud.** A strong candidate notices that both kinds of expiry follow arrival order, says "average, not worst case" about the clean-up, and mentions the traders who send one order and never come back: their entries stay until something clears them. They also ask what happens if the venue refuses an order after the gate accepted it. Giving the value back would leave a hole in the running totals, and that calls for a tree of partial sums or for keeping the totals in blocks.
