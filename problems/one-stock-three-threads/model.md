# Model answer

There are three faults, and `volatile` cures only one.

**Seeing a write.** `bid`, `ask` and `stopped` are plain fields. A read is only guaranteed to see another thread's write when something orders the two: a lock, a `volatile` write and a later read of the same field, a thread start or join. `watch` does none of this. The compiler may read `stopped` once, keep the value and loop for ever, and it may keep old prices too. The `volatile` write in `messages++` does not help, because `watch` never reads `messages`.

**One step or several.** `messages++` reads, adds and writes. The price thread and the trade thread can both read 41 and both write 42. `volatile` makes each read and each write visible, but it does not join them. The total is too low at the end of the day. Use `AtomicLong`, or `LongAdder` when many threads count and few read. With one counter for each thread there is nothing to share.

**Two fields, one fact.** Even if `bid` and `ask` were `volatile`, `watch` could read the ask of one quote and the bid of the next. The screen then shows a gap that never existed, perhaps a negative one. Put both prices in one immutable object and publish it with one write:

```java
record Quote(long bid, long ask) {}
private volatile Quote quote;
```

The reader copies the reference to a local variable once and uses only that. The cost is one small object for each quote. A lock around both fields also works. If creating objects is a problem, a version number checked before and after the read works, but it is easy to get wrong.

**A smaller point.** The language allows a plain `long` to be written in two halves of 32 bits. 64-bit Java does not do this in practice. A `volatile long` is always written whole.

**In production.** Such faults depend on the compiler, the processor and the load, so a passing test proves little. Count impossible values, such as a bid above the ask, and compare totals with the exchange.
