# Model answer

**Prove it.** Start with `-Xlog:gc*,safepoint` and record orders with timestamps. Collectors also work while the program runs, so compare each stall with the pauses in the log, not with whole collections. If they match in start and length, the team is right. If not, look at the time that threads take to stop (to reach a safepoint), processor limits on a container, and swapping.

**What drives the pauses.** On a server like this the default collector is G1. It stops all threads to collect young objects and copies those still in use. Dead objects cost almost nothing, so the length of a pause depends mostly on how much survives. How often it happens depends on the allocation rate and on the space for young objects, which G1 adjusts by itself. Its default goal, not a promise, is at most 200 milliseconds. So 5 to 40 is normal for G1, but not good enough here.

**What to change, in order.**

1. Create less on the hot path. Profile allocations under real load. Usual finds are boxed numbers and strings built for logs that are switched off.
2. Look for objects that live a little too long, for example in long queues. They are copied repeatedly.
3. Choose a collector for the goal. ZGC does almost all its work while the program runs, with pauses normally below a millisecond at any heap size. It treats young objects separately as an option in Java 21, and by default from 23.
4. Set the smallest and largest heap to the same size, and touch the memory at the start.

**The price.** Collectors with short pauses use more processor time and need spare memory. If the program creates objects faster than ZGC frees them, threads that allocate must wait. A larger heap makes collections rarer, but not always shorter.

**Pools.** Reuse helps for a few large buffers. For small objects it often hurts: they become old and can be shared by mistake.

**Worth saying.** "I would compare the 99.9th percentile before and after, one change at a time, on a busy day."
