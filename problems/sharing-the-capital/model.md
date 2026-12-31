# Model answer

**The idea.** Once some strategies are decided, only one thing about them matters to the others: how much
capital is left. So for each strategy and each amount of capital, work out the best that this strategy and all
later ones can do with that amount. Each answer needs only the answers for the next strategy: leave this one
out, or take one of its sizes and look up what the later ones make of the rest.

**Least capital among equal gains.** The two aims become one number. Count a size as `gain * (capital + 1) - size`.
All sizes taken together use at most `capital`, so one more unit of gain always outweighs them. The highest sum is
then the highest gain and, among those, the least capital. Comparing pairs works as well, and is a little slower.

**The smallest list.** The result compares choices from the first strategy on, so the first strategy must be decided first.
That is why the table is built from the last strategy to the first. For each amount of capital, store the first option
that reaches the best worth, and start with "left out". Then walk forward once: read the option for strategy 0 at full
capital, take off its size, and go on with strategy 1. Built the other way round, the walk would start at the last
strategy, and equal choices would be settled by the wrong end of the list.

**Cost.** The time is the number of strategies and sizes together, times the capital: about 2.4 million steps here. The worths
need two rows at a time. The stored options need one small number for each strategy and each amount of capital, about 400,000.

**Traps**

- Updating a single row in place while going through the sizes of one strategy. It can then take two of them.
- Taking the best gain for each unit of capital first. A size that looks good can block a better pair.
- Trying every combination. Even five sizes and 200 strategies give far too many.
- Keeping a whole list of choices for each amount of capital. It is correct, but it copies a lot.
- Weighing gain against capital with a fixed number such as 1,000. It fails when the capital is larger.
- Sums that pass 32 bits. With the combined number, the largest values are near 4 * 10^14, which fits in 64 bits.

**Worth saying out loud.** "The time grows with the capital as a number, so I would choose the unit with care: thousands
of dollars, not cents. The sum also assumes that the gains simply add up. If two strategies trade the same idea, they
lose together, and I would want to see that risk before I believed the total."
