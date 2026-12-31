# Model answer

**The idea.** Turn the question round. Finding the best rate directly is hard, but checking one rate is easy:
walk through the batches, wait where needed, add the minutes for each, and compare the end with the deadline.
A higher rate never makes any batch finish later. So the rates split into two parts: all that are too slow, and then all
that are fast enough. The first rate of the second part is the answer, and halving the range finds it.

**Where to look.** The lowest rate is 1. The highest that can matter is the size of the largest batch. At that rate
every batch takes one minute, which is the least it can take. So if that rate is too late, no rate works, and the answer is -1.

**Checking one rate.** Keep one number, the minutes that have passed. For each batch, first move it forward to the
arrival if the batch is not there yet, then add the size divided by the rate, rounded up. The rounding belongs to each batch,
because two batches cannot share a minute.

**Cost.** One check reads the list once. Halving a range of 2,000,000,000 rates takes at most 31 checks. The check of the top rate and the search
for the largest batch make at most 33 passes over 50,000 batches. The extra memory is constant.

**Traps**

- Dividing the total number of parts by the time. This ignores both the lost ends of minutes and the waiting. It gives
  a rate that is never too high, but it is often too low. Counting up from there by ones can take
  hundreds of millions of steps, even if the bound takes the waiting into account.
- Treating a wait as if it only mattered for the last batch. Time lost early may push every later batch back.
- Overflow. The minutes need 64 bits. So does `size + rate - 1`, which can reach almost 4,000,000,000. So does the sum of
  the two ends of the range, if the middle is computed as `(low + high) / 2`.
- Rounding up with decimals. Double precision is exact enough for these limits. Single precision is not: it can lose a part before the division even starts. Whole numbers avoid the question.
- Ending the search one step off. It helps to say what is always true: `high` is a rate that is in time, and every rate below
  `low` is too slow. When the two meet, that is the answer.

**Worth saying out loud.** "The search is only allowed because a faster rate can never finish later. I would say why before
I write it. If the machine needed a pause that grew with the rate, that would no longer be certain, and I would have to
think again. The order of the batches does not need a decision here, because the list fixes it."
