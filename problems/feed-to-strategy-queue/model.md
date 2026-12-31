# Model answer

**What is wrong.** `slots_` is ordinary memory, written by one thread and read by the other. That is safe only if the write *happens before* the read. The indexes are atomic, but every access to them is `memory_order_relaxed`, which promises nothing about other memory. So this is a data race, and its behaviour is undefined.

**How the old price appears.** The strategy sees the new `tail_`, but the write to the slot is not visible to it yet. It then reads what the slot held 1024 messages ago, or half of an old quote and half of a new one.

**The fix.** Two pairs are needed.

- `push` stores `tail_` with `memory_order_release`, and `pop` loads `tail_` with `memory_order_acquire`. A `pop` that sees the new value also sees the quote written before it.
- `pop` stores `head_` with release, and `push` loads `head_` with acquire. Otherwise `push` may reuse a slot that `pop` is still reading.

Each thread may still load its own index relaxed, because no other thread writes it.

**Why x86 hid it.** x86 does not reorder ordinary loads with each other, nor ordinary stores with each other. ARM may do both. But the C++ rules are the same everywhere, and a compiler may reorder relaxed accesses on x86 too. A year without trouble proves nothing.

**Cost.** On x86, compilers use plain `mov` instructions for acquire loads and release stores of such an index. 64-bit ARM has its own load-acquire and store-release instructions, which are cheap. The default, `memory_order_seq_cst`, is also correct, but on x86 the usual compilers then turn each store into a locked instruction or add a fence. `volatile` is no fix: it gives neither atomic access nor order between threads.

**How to find it.** Run a stress test under ThreadSanitizer. It checks the promised order rather than what the processor happened to do, so it can report this race on an x86 machine. A stress test on ARM helps too, but can pass by luck.

**Worth adding.** `head_` and `tail_` probably share a cache line, which costs speed but not correctness.
