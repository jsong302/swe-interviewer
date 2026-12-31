# Model answer

**The idea.** Treat every trade as at most two steps: close up to the size of the position, then open a lot with what is left. A sign of +1 or -1 for the direction lets one formula cover long and short, so there is no second copy of the logic to get wrong.

**Open profit.** Added over all open lots, `shares * (mark - entry)` becomes `total shares * mark - total cost`. Neither total depends on the mark, so keep both up to date as lots open and close. Each closed share removes its own entry price from the cost, not the price it was closed at. With whole cents the totals are exact and cannot drift.

**Two orders.** The oldest lot is at the front of a queue. The worst lot is at the top of a heap ordered by entry price, then age. Both hold the same lot objects. When a lot reaches zero shares it is removed from the order that closed it, and it stays in the other with nothing left. When it later comes to the front there, it contributes nothing and is dropped. When the position is empty, clear both, because the meaning of "worst" depends on the direction. The C++ reference makes the other choice: two sorted containers, and a lot leaves both as soon as it is closed.

**Cost.** `openProfit` is constant time. Opening a lot is O(log n). A close can touch many lots, but each lot leaves each order once, so the work averages O(log n) per lot ever opened. Memory can exceed the number of open lots, because closed lots may wait behind an open one. If that matters, rebuild the heap when more than half of it is closed, or use a balanced tree and remove lots at once.

**Traps.**

- Losing the leftover shares when a trade is larger than the position.
- Reducing the cost by the exit price. The first answers look right and later ones do not.
- Using the average price of the position. The totals agree once everything is closed, but the profit of each trade does not.
- Ordering by highest price when short, or breaking ties by the wrong age.
- Letting `closeWorst` open a position in the other direction.

**What a strong candidate says.** "A call to `openProfit` should not depend on how many lots I hold, so I will keep totals." Then, at stage 3: "The lots are shared by both orders, so the number of shares lives on the lot, and that is the only truth." They mention that one large close is slow by itself but paid for by the fills before it. They also offer a cheap safety check for production: recompute the totals from the lots now and then, and raise an alarm if they differ.
