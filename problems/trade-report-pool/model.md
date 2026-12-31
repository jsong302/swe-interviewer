# Model answer

**The missing reports.** `submit` catches whatever the task throws and stores it in the `Future`. It only comes out when somebody calls `get`. `onTrade` throws the `Future` away, so every failure is silent. With `execute`, the exception would at least reach the thread's handler for uncaught exceptions, which prints it by default. Better still, catch it in the task, log the trade id and decide whether to try again.

**The full stop.** `report` runs on a pool thread and then waits for a second task on the same pool. If four reports start together, all four threads wait for lookups that sit in the queue. No thread is left to run them, so nothing moves again. On quiet days a thread was always free, which is why it took months.

**The memory.** `newFixedThreadPool` uses a queue without a limit. `onTrade` never waits and is never refused, so each new trade is added behind the stuck ones until memory runs out. A slow service alone would cause a backlog that nobody sees.

**How to confirm.** Take a thread dump, for example with `jstack`. All four pool threads are waiting in `Future.get`, called from `report`.

**The change.**

- Call `services.address` directly in `report`. The thread waited for it anyway, so the second task gained nothing.
- Build a `ThreadPoolExecutor` with a bounded queue, and choose what happens when it is full. To run the task on the caller would hold up the thread that reads trades. A report that must not be lost belongs in a file or table first.
- Set a time limit on every network call, inside the client library.

**Other pools.** `newCachedThreadPool` has no waiting queue, but no limit on threads either, so the same morning brings thousands of them. From Java 21, a virtual thread for each task makes waiting cheap and removes this deadlock. (Before Java 24, one that waits inside a `synchronized` block still occupies a real thread.) It limits nothing, so the calls to other services still need a bound, such as a `Semaphore`.
