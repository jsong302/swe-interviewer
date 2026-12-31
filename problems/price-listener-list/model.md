# Model answer

**Changing a list while going through it.** `publish` loops over the list. A listener that has had enough calls `leave` from inside that loop. An `ArrayList` counts its changes, and its iterator usually notices a change at the next step and throws `ConcurrentModificationException`. No second thread is involved, in spite of the name.

**The quiet version.** In OpenJDK, when the listener before the last one leaves, the size drops by one, and the loop believes that it has reached the end. The last listener misses the price and nothing is thrown. This is the worse fault. The check in the iterator is only an aid for finding mistakes, and the documentation says not to rely on it.

**The leaked list.** `listeners()` hands out the list itself. Everyone who receives it can empty the feed, and a screen did. A list from `Arrays.asList` over the feed's own array is no cure: it refuses `clear`, but `set` still writes through.

**The repair.** Loop over a copy, so the group is fixed at the moment when `publish` starts. Return a copy, or a view through `Collections.unmodifiableList`. The view costs less, but it changes when the feed changes. State which of the two you promise.

**Tempting half repairs.** A loop by index throws nothing, but it skips the neighbour of whoever leaves. A loop from the back does not skip anybody, but it breaks the promised order, and it fails again as soon as one listener may remove another.

**The cost.** Copying for every price creates an object each time. With many prices and few changes, `CopyOnWriteArrayList` is the better choice: it copies when somebody joins or leaves, and a loop always sees the group as it was at the start. It is also safe with several threads, although a listener may then get one more price after it has left. The list must still not be handed out.

**Also worth saying.** One listener that throws stops the loop for all behind it. Decide on purpose whether to catch, log and go on.
