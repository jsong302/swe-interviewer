# Model answer

**Late heartbeats.** All tasks of an event loop run on one thread, and a task keeps that thread until it really has to wait. `flush` and `os.fsync` are ordinary blocking calls. For 5 ms nothing else runs, and the sleeping heartbeat cannot wake up.

A burst makes it worse. `async for` waits only when no complete line is buffered. If 500 lines are already there, the loop handles all of them without giving anyone a turn: 500 × 5 ms = 2.5 s.

**Missing replies.** A fill for an id that is not in `working`, such as a repeated message, raises `KeyError`. That ends `read_replies`. The exception is stored in the task until somebody awaits it or asks for it. `run` only waits for `closed`, so nobody does. Asyncio logs "Task exception was never retrieved" when the task object is destroyed, but `self.tasks` keeps it alive. Heartbeats continue, so the exchange thinks that all is well.

**What to change**

- Save with `await asyncio.to_thread(...)`. The loop stays free, and waiting for each save before the next one keeps the order. Better still, let one writer save many replies with a single `fsync`.
- Run both loops in an `asyncio.TaskGroup` (Python 3.11 and later). If one fails, the group cancels the other and raises an `ExceptionGroup`. `await asyncio.gather(...)` also raises the first error, but does not cancel the other task. Awaiting the two tasks in turn is not enough: the first `await` never ends.
- Decide what an unknown id means. Log it and check the orders with the exchange, rather than ignoring it.
- After a failure, close the connection and raise an alarm. Half a session is worse than none.

**Finding it.** Asyncio's debug mode (`PYTHONASYNCIODEBUG=1`) logs every step that holds the loop for more than 100 ms. In production, a small task can measure how late its own `sleep` returns.

**A related trap.** The loop keeps only weak references to tasks. Keep your own, as this class does.
