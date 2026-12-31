## The bug

The handler returns to live when it keeps no more early updates. It takes an update out only if its number is exactly one above the last applied. But an update can be kept and then stop being needed, in two ways:

- A snapshot covers it. After update 4 is kept and a snapshot for 5 arrives, the next number wanted is 6, and 4 will never match.
- It was delivered twice. The first copy is applied, and the second is now too old.

The old update has the lowest number, so it stays in front and blocks everything behind it. Applied numbers only go up, so no later update or snapshot can ever free it. From then on every update is only stored: the handler never recovers and its memory grows. On other days the snapshot happens to end just before the first kept update, and all is well.

## The fix

In the loop that catches up, take out every kept update whose number is at or below the next one wanted. Apply it only if it is exactly the next one, otherwise throw it away. Each update is added and removed once, so the cost stays O(log n) per update.

This keeps one simple rule: after catching up, everything kept is above the next number wanted. If something is left, an update is really missing.

## Traps

- Emptying the list on a snapshot loses updates with higher numbers that arrived before it. They are still needed.
- Removing old updates only when a snapshot arrives cures the example, but not the update that came twice.
- Loosening the comparison without checking before applying counts a change twice.
- Setting the state to live after any snapshot hides a gap that is still there. Wrong numbers shown as live are worse than no numbers.

A strong candidate says: "What must be true to get back to live, and can anything make that impossible for good?" They would also ask for an alarm on time spent in recovery.

## The review

Test the position limit with the worst mix of fills. One sum for buys and sells lets an open sell make room for a buy that is too large, so the two sides must be counted apart. Then ask what happens without data: with no last price the check compares the order with itself and always passes. Then look at the order of the steps: an order refused for its price has already been added to the open orders, and nothing removes it.

Last, compare costs. A read of a network file takes 1 to 20 ms, and the check has 50 microseconds. Keep the limits in memory and refresh them from another thread. If the read fails, keep the last good limits and raise an alarm.
