# Model answer

**The rule.** In the normal build of CPython, a thread must hold the global interpreter lock (GIL) to run Python code. Only one thread holds it at a time. A thread releases it while it waits for the network, and a busy thread is asked to hand it over every 5 ms by default.

**Job A** takes 400 × 0.2 = 80 s in a row. With 8 threads, 8 requests wait at the same time, so it takes about 10 s. More threads or `asyncio` go further, until the server objects.

**Job B** still takes about 40 s, or slightly more. The threads take turns on what amounts to one core. Use a `ProcessPoolExecutor`: each process has its own interpreter and its own lock. The best case is 5 s, plus starting the processes and pickling the data both ways. Send a few large chunks, not 2 million small tasks. A library that does the arithmetic in compiled code may win by more, on one core.

**The free-threaded build** has no such lock while it runs. It is a separate, optional build: experimental in 3.13 and officially supported from 3.14. The normal 3.14 build still has the GIL.

- Job B's 8 threads can use 8 cores. The gain shrinks if they keep touching the same objects.
- Job A hardly changes, because waiting threads never needed the lock.
- One thread runs somewhat slower. The 3.14 documentation gives about 1% to 8% on average, depending on the platform.
- Importing an extension module that is not marked as ready turns the GIL back on, with a warning. `sys._is_gil_enabled()` tells you.

**What does not change.** `count += 1` is a read, an addition and a write. No build promises that it happens in one step. The GIL protects the interpreter, not your logic. Single operations on a `dict` or `list` stay safe, but a check followed by an update needs a `threading.Lock` in every build.

**Worth saying out loud.** "First I ask whether the job waits or computes."
