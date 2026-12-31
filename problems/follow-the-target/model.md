# Model answer

**The idea.** What you did earlier matters to the future only through the position you hold now. So keep one
number for each position from `-limit` to `limit`: the lowest total cost of standing there after this step. Start
with 0 at position 0 and nothing else reachable. After the last step, the answer is the number at position 0.

**One step.** To get to a position you either stay, which is free, or come from another position, which costs
the ticket plus a cost for each lot. Trying every pair of positions is correct, but squares the number of positions.

**Making a step cheap.** The cost for each lot is the same all the way, so think of a trade as moving one lot at a
time. Going up through the positions once, the cheapest way to arrive by buying is either to be here already, or
to arrive one lot lower in the cheapest way and buy one more. Going down once does the same for selling. Leave the ticket out
of both passes, because it is paid once for a trade of any size. At the end compare staying with trading plus one
ticket, then add the cost of missing the target.

**Cost.** Steps times positions, with three short passes at each step. Only one row of numbers is kept.

**Traps**

- Being greedy. The right trade now depends on whether the wish will last, which only later steps show.
- Considering only "stay" or "go to the target". With a cost per lot, it can be best to go part of the way, for
  example to the level that several later targets share.
- Adding the ticket inside the passes, which charges it for every lot.
- Cutting a target to the limit. It cannot be reached, but every lot of the gap still costs `risk`.
- Totals that do not fit in 32 bits.

**Worth saying out loud.** "The two passes rely on costs not being negative. If the cost of a lot grew with the size of
the trade, as it does in a real market, they would no longer be enough and I would have to use the slower
version or find another structure. And this answer knows the future, so in practice it is a yardstick for a live rule, not
the rule itself."
