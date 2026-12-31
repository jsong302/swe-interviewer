## The bug

When an order finishes, its row goes back on the free list at once, but the list of rows for its symbol still contains that row. The program plans to clean up later: the next time someone reads the symbol, rows with no open shares are dropped. That works only if the read comes before the row is given to another order. If a new order takes the row first, it has open shares again, so the old symbol now counts an order that belongs to a different one.

That is why it needs a busy day, and why reading the exposure at the right moment hides it. A restart builds all the lists again from the open orders, so the numbers are right until rows are reused.

## The fix

Take the row out of the list of its symbol before putting it on the free list. The rule is simple to state: a row on the free list is mentioned nowhere else. After that, reading needs no cleaning.

Removing from a list costs time in proportion to the open orders of that symbol. If one symbol can have 20,000, use an ordered set of rows (`LinkedHashSet`, a `dict` with no values in Python, or a `std::list` in C++ with the place of each row remembered), which keeps the order and removes in constant time.

## Traps

- Checking on read that the row still has the right symbol makes the example pass. It fails when the new order is in the same symbol: the row is then in the list twice, and its shares count twice. Removing repeats fixes the sum but leaves the ids in the wrong order.
- An order can finish through a cancel or through a fill. Repair the one place both go through.
- In Java, `List.remove(int)` removes by position. Use `Integer.valueOf(row)`.

A strong candidate says: "Restart cures it, so the stored orders are fine and something derived from them is out of step. Which structures know about an order, and who updates each one?" They also suggest a check in production that adds up exposure from the order map now and then and compares.

## The review

Follow a batch through a failed insert: the waiting list is already empty, so the rows are gone. Then read what the change did not touch: `close` was right when nothing waited, and now loses the last fills of the day. Then follow the threads. The change promises that trading never waits for the database, but a full batch is inserted on the trading thread, and the timer holds the lock while it inserts. Last, the wait is measured from the newest fill, so a steady trickle keeps pushing the write back.

A good correction keeps rows until the insert has succeeded, inserts outside the lock, and lets only the timer thread write.
