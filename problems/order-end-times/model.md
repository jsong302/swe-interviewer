# Model answer

## The bug

`expire` relies on one promise: every live order has a timer at or before its end time. A timer that rings too early is harmless, because the code sees that the order ends later and sets a new timer. A timer that rings too late is not.

`amend` breaks the promise when it moves the end time **earlier**. Only the old, later timer exists, so nobody looks at the order until then. The cancel goes out late, by the difference between the two times. Moving the end later works, which is why most amended orders behave.

The fix is to add a timer in `amend` when the new time is earlier. The old timer stays in the heap and does no harm: when it rings, the order is gone, or it has a later end and gets a new timer. An amend then costs O(log n), and `expire` still touches only timers that are due.

**Traps**

- Searching all open orders in `expire` gives the right answer, but does it a thousand times a second.
- Changing the old timer in place breaks the order of the heap, so other orders go wrong now and then.
- Adding timers and dropping the check in `expire` ends extended orders too early.
- Comparing the end time with `now` and not with the timer's own time returns orders in the wrong order.

A strong candidate states the promise in words, then asks of each method: "does this keep it?"

## The change

- **`add` and `drain` run at once with no lock.** A thread can fetch the old list, pause, and add its fill after the drain has finished with it. In Java and C++ the list itself can also break. How often this happens in Python depends on the version, so do not rely on it.
- **A failed flush loses the batch.** The fills have left the list before they are safe. Remove them only after the flush succeeds.
- **`close` forgets what is waiting.** Every restart can lose up to 10 ms of fills.
- **The counter drifts.** Adding one is a read and a write, so two threads can count as one. The error never heals, and the limit ends up wrong.
- **One flush per fill.** At 5 ms each, that allows 200 fills a second, so the batching gains nothing.

A strong reviewer says first that `add` has already promised the fill is accepted, so each path from there to the disk must be checked. They also ask for an alert on failed flushes and on the number waiting.
