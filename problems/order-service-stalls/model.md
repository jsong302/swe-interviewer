# Model answer

**Prove it.** Start with `-Xlog:gc*,safepoint` and record orders with timestamps. If each stall matches a collection of the same length, the team is right. If not, look at the time threads need to reach a safepoint (the point where Java can stop them all), processor limits on a container, swapping. JDK Flight Recorder shows most of this at a low cost.

**What drives the pauses.** On a server like this the default collector is G1. It stops all threads to collect young objects and copies those still in use. Dead objects cost almost nothing, so the length of a pause depends mostly on how much survives. The allocation rate decides how often it happens. The default target is 200 milliseconds, so 5 to 40 is normal for G1 and not a fault.

**What to change, in order.**

1. Create less on the hot path. Take an allocation profile under real load. Usual finds are boxed numbers in maps, strings built for logs that are switched off, and temporary lists.
2. Look for objects that live a little too long, such as long queues and caches. They are copied again and again.
3. Choose a collector for the goal. ZGC does almost all its work while the program runs, with pauses normally below a millisecond at any heap size. It handles young objects separately as an option in Java 21, by default from 23, and always from 24.
4. Set the smallest and largest heap to the same size, and touch the memory at the start.

**The price.** Collectors with short pauses use more processor time and need spare memory. If the program creates objects faster than ZGC frees them, threads that allocate must wait. A larger heap makes collections rarer, but not always shorter.

**Pools.** Reuse helps for a few large buffers. For small objects it often hurts: they become old and can be shared by mistake.

**Worth saying.** "I would compare the 99.9th percentile before and after, one change at a time, with recorded market data from a busy day."
