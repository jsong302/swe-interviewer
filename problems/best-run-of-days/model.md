# Model answer

**The idea.** Look at the best run that ends today. It can only be built from the best runs that ended yesterday,
so two of them are enough to carry along: the best run in which every day counts, and the best run in which at most one
day is left out.

For the first, today either continues yesterday's run or starts a new one. For the second there are three ways. Today
continues a run that may have used up its free day already. Or today is the day left out, on top of a run that had counted
every day. Or nothing is left out at all, and it is the first kind. The answer is the best run of the second kind
over all days.

**Why nothing is lost.** Whatever today adds, it adds the same amount to every run that ended yesterday. So a run that was worse
yesterday, with the same right to leave a day out, can never overtake. That holds for equal totals as well: of two runs with the
same last day, the one that started later is shorter, and stays shorter.

**Equal totals.** Keep the first day next to the total. For the same total and the same last day, prefer the later
first day. Over all days, replace the best run only if the new one earns more, or the same in fewer days. The days are
visited in order, so the earliest of equal runs stays.

**Cost.** One pass, with a fixed amount of memory.

**Traps**

- Finding the best run first and removing its worst day afterwards. A loss that the free day would bridge has already
  split the run in two.
- Starting from a total of 0. When every day lost money, the answer must be the smallest loss.
- Letting a run leave out its only day. That is easy to do by accident, because a value of 0 for "nothing yet" looks harmless.
- Continuing a run whose total is exactly 0. The total is right, but the run is longer than it has to be.
- The totals can reach 2 * 10^14, which needs 64 bits.

**Another good way.** For each day, work out the best run that ends there and the best run that starts there, with every day counted.
Then, for each day that has a neighbour on both sides, join the run that ends before it to the run that starts after it. Compare all of these with the best run that leaves
nothing out. It is just as fast, but it keeps two more lists and needs care with equal totals.

**Worth saying out loud.** "I test this against a version that tries every run, on short lists of small numbers, because
that is where equal totals and zeros show up. And as a measure of a strategy this flatters: the best run of many days looks
good even when the results are pure chance."
