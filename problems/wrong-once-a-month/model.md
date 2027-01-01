# Model answer

## Short answer

"Keep the lock if it is harmless, but leave the ticket open. You may be right, but two quiet weeks don't show it." Suppose the fault strikes at random, once a month on average, always equally likely. Then an unfixed program has two quiet weeks about 60% of the time, and three quiet months about 5% of the time. If it is tied to a monthly job, ask whether that job ran in those two weeks. If not, they say nothing. I want an explanation of how one trade gets lost or counted twice, and a test that fails without the lock and passes with it.

## Why

**Use the signs.** A restart helps, so what is stored is probably right and the copy in memory wrong. One trade is missing or counted twice. That fits two threads that read the same old value and both write. It also fits a message that was dropped or handled twice after a reconnect, or a trade that arrived while the start-up copy was loading. A lock around the update cures only the first, and only if every path takes it.

**Find it.** List every place that touches the count, including readers and the start-up. Ask what may happen between any two lines. Then make it likely: many threads, one company, pauses at the suspicious place, all night. Tools help. ThreadSanitizer for C++ and the race detector in Go report unprotected access even when the result happened to be right. They see only code that ran. They do not report a gap between two steps that are each locked.

**Collect evidence.** Every minute, compare the count in memory with the sum of stored trades, both up to the same trade number. Otherwise a trade on its way looks like a fault. Keep the last changes with time and thread. Then a fault that stays is found in about a minute.

## The case against

Searching costs days. If the harm is small and the comparison raises an alarm, I could close the ticket with a note, and reopen it on the first alarm. That is judgement. It depends on what one wrong trade costs.

## An example

A colleague adds logging, and the fault disappears. Writing the log slows one thread, so the two no longer meet. On faster machines, it comes back.

## Sounds right, but false

- "It no longer happens with logging on, so that fixed it." It moved the timing.
- "In Java, `volatile` makes `count += size` safe." It makes each read and write visible. Two threads can still read the same value.
