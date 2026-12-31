# Model answer

**Understand first.** Follow one crash. The launcher frees the slot if the strategy was starting, `restarts` sets the
next state, and `shutdown` stops everything that relied on it. A strategy can leave the starting state in three ways:
it becomes ready, it exits, or it is told to stop. That list is the key to the first bug.

**Bug 1, in `shutdown`.** A dependent that is stopped while it is still starting never gives its slot back. Each such
stop loses one slot for the day. The fix belongs next to the stop itself, and only for strategies that were starting.
Freeing a slot for every stop looks right in the visible test, but then too many strategies start at once.

**Bug 2, in `strategy`.** The time of the last "ready" survives into the next run. A crash during a start is then
measured from a run hours earlier, so it always counts as the first of a new row. Clear the time when a run starts.
Clearing it only on a crash misses a run that ended because something else died. Setting the crash count to zero on
"ready" breaks the rule on `stableAfter`.

**Hold.** Keep the hold as a flag beside the state. If it replaces the state, a release forgets that the strategy had
failed. Stop the strategy through the same code as its dependents, so order, slots and journal stay right. Calling the
crash path is wrong, because a hold must not touch the crash count or the delay.

**Speed.** Two places look at every strategy: the tick, and the search for dependents. For the second, store the
dependents when a strategy is added. Whatever is up has its needs up, so the search can stop at anything that is down.

For the tick, a strategy can only become startable at a few events: it was added, a need became ready, it crashed, it
was reset or it was released. Offer it to the planner at those events. One heap orders offers by the end of their delay.
A second one orders those that are due by when they were added. A plain queue would start them in the order they became
free, which breaks rule 2. An offer can go stale while it waits for a slot, so check the strategy again when it is taken.

A tick now costs `log n` for each strategy it moves or starts, and almost nothing when there is no work. A crash costs
the number of direct dependents of what went down.

**Said out loud.** "I shared `shutdown`, `slots` and `launcher` together, because the slot rule lives in all three."
"The visible test passes, but I also want a dependent that was already running when its feed died." "This queue is fast.
Does it still start the earliest added first?"
