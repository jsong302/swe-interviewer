# Model answer

**What is going on.** Processors move memory between cores in cache lines: 64 bytes on x86 servers and on many ARM ones, 128 on Apple's ARM chips. Before a core can write one byte, it must own the whole line. `WorkerCounts` takes 16 bytes on our systems, so about four workers share a 64-byte line. They never share a value, but their updates keep taking the line away from each other. This is *false sharing*.

`memory_order_relaxed` does not help. It removes promises about order, not the need to own the line.

**How to prove it.**

- Change only the layout: put `alignas(64)` on `WorkerCounts` (128 on Apple chips) and time it again. If the total now grows with the number of workers, that was the cause.
- On Linux, `perf c2c` lists the lines that cores take from each other, and the code that touches them. It needs no change to the program.
- Check that one worker alone is still as fast as before, so that nothing else has changed.

**The fix.** Give each worker its own line with `alignas`. The standard has `std::hardware_destructive_interference_size` for the number, but not every standard library that we use provides it, so a named constant is common. Since C++17, `std::vector` respects such an alignment. Or let each worker count in a local variable and publish the total now and then.

**Cost.** Each worker now takes 64 or 128 bytes instead of 16. That is nothing for eight workers, but matters for millions of small objects. For a counter that changes rarely, do not bother.

**What remains.** On x86, `fetch_add` is a locked instruction of roughly 20 cycles, even without a rival. Each counter has only one writer, so a relaxed load followed by a relaxed store is enough, and is cheaper. This is only correct while there really is one writer.

The monitoring thread also pulls each line over when it reads. Once a second, that does not matter.
