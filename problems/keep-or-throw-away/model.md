# Model answer

**The idea.** Keep one map with the current state, and change it directly. For each change, remember the key and what it held before, or that it did not exist. These notes form one list, the undo log. `begin` only writes down how long the list is. `rollback` takes notes from the end of the list and puts the old values back until the list has that length again.

**Why it works.** Undoing the latest change first leads back through exactly the states the store went through. An inner `commit` just forgets its mark. Its notes stay in the list, and they lie behind the mark of the outer transaction, which is where they belong. When the outermost transaction commits, nothing can be undone any more, and the list is cleared.

**Counting.** Each write changes at most two counts: one fewer key holds the old value, one more holds the new one. Every write must go through one method, also in a rollback.

**Keys with an end.** A queue ordered by time gives `advance` the keys that end next. An entry in the queue may be out of date, because the key was set again. So compare with the `until` that the key has now, and do nothing if that is later. The end of a key is not written to the log, because no transaction can take it back. When a rollback writes an old value whose time is over, the write method leaves the key out. An old value that is still valid also still has its entry in the queue, because entries leave the queue only when their time has come.

**Traps**

- Not remembering that a key was new, so that it stays after a rollback.
- Letting an inner `commit` drop the notes that the outer transaction needs.
- Moving the notes of an inner transaction to the outer one at each `commit`. This is right, but every level pays for all of them again. In Python, `extend` copies so fast that a test may not show it.
- Forgetting the counts in `rollback`.
- Ending a key at an old time, although it has a new value.
- Taking the clock back together with the keys.

**Cost.** `set`, `get`, `remove`, `begin` and `count` are O(1) on average, and `rollback` is O(1) for each change it takes back. `commit` is O(1), apart from clearing the list, which is paid for by the changes in it. `setUntil` and each queue entry that `advance` removes cost O(log q) for q entries in the queue. Each entry is removed only once, but one `advance` can meet many. Memory grows with the changes in open transactions, and with replaced entries that wait in the queue.

**Out loud.** A strong candidate compares three designs. A full copy makes `begin` expensive. With one layer of changes for each transaction, `get` searches through all layers. The undo log moves the work to `rollback`, and only for changed keys.
