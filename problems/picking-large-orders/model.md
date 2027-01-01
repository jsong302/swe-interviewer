# Model answer

**Line 1: `waiting []`.** `filter` and `map` only describe work. Nothing runs until a call such as `toList` asks for a result.

**Line 2: `[80, 60] [f15, f40, m40, f5, f30, m30]`.**

- The 15 was added after `stream()`, but before the work started. A stream from an `ArrayList` reads the list only when the work starts, so 15 is included, at the front.
- Each order goes through the steps before the next one starts. So `m40` comes before `f5`. The filter drops 15 and 5, and `map` does not see them.
- After two results, `limit` stops the work. The 20 is not looked at.

**Line 3: `20 [m15, m40, m5, m30, m20, f5, f15, f20]`.** `sorted` cannot pass on the smallest order before it has seen all of them. So all five `m` steps come first. After that, orders move one at a time again, from small to large. 20 passes the filter, and `findFirst` stops there.

**What is promised.** The Stream API promises the results: `[80, 60]` and 20. It also promises that nothing runs before a result is asked for, and that the added 15 counts. It does not promise the order of the noted steps, or that every step runs. What you see here is how the usual JDKs from 17 on do it. For example, `count` may skip `map` when the size is already known.

**In production.** A stream that nobody asks for a result does nothing, without any error: orders that should be cancelled in a `map` step stay open. A method that returns a `Stream` may run its steps much later, when the list has changed. A stream can be used only once. The JDK usually answers a second use with an `IllegalStateException`, but the API does not promise it.

**What it costs.** `filter`, `map` and `limit` store no orders here. `sorted` holds all of them in memory, and cannot finish on an endless stream.

**Advice.** Filter before you sort. Keep steps free of side effects, such as counting or sending. Use a plain loop for actions.
