# Model answer

**The idea.** Go through the quotes in the order they arrived. For each symbol, keep a quote only if it was made at the same time
as the last kept quote or later. A quote that fails this test was already out of date when it arrived, and it can
never be the answer to any trade. In the list that is left, neither the time of arrival nor the
time the quote was made ever goes down. So for a trade, find the last kept quote that had arrived by then, with a binary search. That one quote is
the answer, or, if it is too old, there is none.

**Why one quote is enough.** All other known quotes were made earlier, or at the same time and arrived before it. If
the last one is too old, the others are too.

**Two times with two jobs.** The time of arrival decides *whether* a quote is known. The time it was made decides *which*
known quote is the last, and how old it is. Using the time it was made for everything lets a trade see a price that
was still on its way. In a test of a trading idea on old data, this gives profits that nobody could have earned.

**Cost.** One pass over the quotes, and then a number of steps for each trade that grows with the logarithm of the
quotes of its symbol. The memory grows with the number of quotes that were kept. The alternative is to sort the trades by
time and walk through both lists together, with one current quote for each symbol. That needs less memory for quotes, but the answers must be
put back in the order of the trades.

**Traps**

- Taking the quote that arrived last. After a late one, the price would jump back in time.
- Searching backwards from the trade until something fits. This is quick on a good day, and very slow when a line sends an hour
  of old quotes again. Searching from the end of the list for every trade is slow even on a good day.
- Searching a list that still holds the late quotes as if it were sorted by the time they were made.
- The boundaries: a quote that arrives in the same ms as the trade is known, an age of exactly `oldest` is fine, and of two
  quotes made at the same time the one further down counts.
- Assuming that every symbol has a quote, or that the trades are sorted.

**Worth saying out loud.** "I trust the statement that quotes are listed in the order they arrived. In production I would check
that, and I would count the late quotes, because many of them mean that a line has a problem. I would also ask whether
the two clocks agree. If not, a quote may seem to be made after it arrived."
