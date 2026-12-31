# Model answer

**The idea.** For each new price you need two numbers: the highest and the lowest price still in reach.
Once a newer price is at least as high as an older one, the older one can never be the highest again,
because it also leaves the window first. So keep a queue of the prices that could still become the
highest. Prices fall from front to back, and a new price removes everything at the back that it beats.
The front is the current highest. A second queue does the same for the lowest.

**When a price leaves.** The usual version of this drops a price when its own arrival is too old. Here a
price stays in force until the next one arrives, so it leaves when the arrival of *the next price* is at or
before the start of the window. Storing positions rather than prices makes that easy to look up.

**After a pause.** Clear both queues and note when to resume. Ignored prices never enter the queues, so
the price in force when the cooldown ends has no effect either.

**Cost.** Every price enters and leaves each queue at most once, so the total work grows in line with the
number of prices, whatever the window. The extra memory is at most one window of prices.

**Traps**

- Remembering only the highest and lowest, and looking back when one drops out. This is fine on a flat
  market, and very slow in a steady fall, when the highest drops out on every price. That is exactly when a
  guard like this has to be quick.
- Using the price's own time. In a slow market the only earlier price may be older than the window, and a
  jump from it is then missed.
- The boundaries: a price replaced exactly at `t - window` is out, a swing of exactly `limit` pauses, and a
  price exactly at `t + cooldown` is used.

**Worth saying out loud.** "A balanced tree with counts would also work and is easier to get right, at a
logarithmic cost for each price. In production I would also ask what happens when no price arrives, because a
guard driven only by prices cannot tell a calm market from a dead feed."
