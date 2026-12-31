# Model answer

**The idea.** Between two events nothing about the turns is random. Call one pass over the open orders a
round. In each round every open order gets one lot, always in arrival order. So an order that arrives in round
`r` wanting `q` lots gets its final lot in round `r + q - 1`, at its own place in line. That can be written down when
the order arrives, and later arrivals, completions or cancels do not change it.

That gives a small state: the current round, and the order that got the latest lot. The lots an order has are then
simple arithmetic: rounds since it joined, plus one if its turn in this round has passed.

**A trade.** Look at the next order due to complete, using a heap on (round, order number). The lots needed to reach
that turn are whole rounds times the open orders, plus the difference in place. If the trade is
big enough, jump there, close the order and repeat. If not, nobody completes, so a single division gives the
new round and the new place.

**Places.** Both steps need "how many open orders are at or before this one" and "which is the nth open order".
A tree of counts over the order numbers (a Fenwick tree) answers both in logarithmic time.

**Cost.** Each order completes once and each trade has one final jump, so the total is `n log n`. The number of lots
never matters.

**Traps**

- A rotating queue looks natural, but puts a newcomer directly behind the order served last. The rule puts it
  behind the newest order.
- Starting every trade from the oldest order quietly favours old orders.
- Rounds times orders does not fit in 32 bits.
- A cancelled order stays in the heap. Skip it when it reaches the top.
- Skipping whole rounds is not enough on its own: small trades against a deep queue still walk most of it.

**Worth saying out loud.** "A sorted array of open orders with binary search is much less code. Removing from the
middle moves memory, but for a hundred thousand orders that is quick, and in a timed test I would write that first.
I would also check the result by handing out lots one at a time on small random inputs."
