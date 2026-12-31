# Model answer

**The idea.** Turn each sprinkler into the stretch it waters, from `position - reach` to `position + reach`. Then work from
left to right. Suppose everything from 0 to some point is wet. The ground just after that point still needs
water, so one of the next sprinklers must start at or before it. Of all that do, turn on the one that reaches
farthest. Repeat until the end of the strip is wet.

**Why it is right.** Take any solution. Some sprinkler in it waters the ground just after the wet part. Replace that one with the
sprinkler that reaches farthest. Nothing before it gets dry and nothing after it is lost, so the solution still works and is no
larger. Doing this at every step turns the best solution into ours, with the same number.

**Doing it in one pass.** Sort the stretches by where they start. A sprinkler that starts early enough for this step also starts
early enough for all later ones, so remember only the farthest end seen so far and never look at a sprinkler twice.
If that farthest end is no farther than the wet part, there is a gap, and the answer is -1.

**Cost.** Sorting takes `n log n` for `n` sprinklers. The pass after it is linear. The length of the strip does not matter, which
is important here: an array with one entry for each millimetre would need two billion entries.

**Traps**

- Sorting by position. A strong sprinkler far to the right may start earlier than a weak one on its left.
- Turning on the strongest ones first. A strong sprinkler in the middle can be a waste when its two neighbours are needed anyway.
- `position + reach` can be 4,000,000,000, which does not fit in 32 bits. Convert before adding, not after. The
  difference between two starts can be as large, so do not sort by subtracting them as 32-bit numbers.
- Points and stretches. The ground is continuous, so a sprinkler must start at or before the end of the wet part. Starting
  one millimetre later leaves a dry gap.
- Stopping when the sprinklers run out, without checking that the end of the strip is wet.
- Looking through all sprinklers again for each step. It gives the right answer, but it is quadratic when many weak sprinklers are needed.

**Worth saying out loud.** "Sprinklers with a reach of 0 water a single point, so they never help, and they need no special case. If
each sprinkler had its own cost, taking the farthest one would no longer be right, and I would work out the cheapest way
to water everything up to each end instead."
