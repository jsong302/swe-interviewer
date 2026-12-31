# Model answer

**Stage 1.** Keep the times in a sorted list, or sort when somebody asks. With `n` times the middle is at position `(n + 1) / 2`,
counted from 1 and rounded down. That one rule covers odd and even numbers.

**Stage 2.** A billion equal times cannot be stored one by one, so keep a count for each different time. A common answer keeps the lower
part and the upper part in two heaps of different times, each with its inner end on top, and the total count of each part. The lower heap holds
only as many of the shortest times as it needs to reach the position of the middle, so the middle is on its top. After a change, times
move across, each with its whole count, until that is true again. The prompt promises that these are few. A time whose count has fallen to 0 stays in its heap until it
comes to the top. One call may then drop many of them, but each is dropped once, so a change costs O(log n) on average for `n` different times.

**Stage 3 breaks that answer.** Two parts know one place in the order and nothing about the others. What helps is that all times lie
between 0 and 100,000. A position is found by adding counts from the shortest time up, and the work is to add them in large
steps.

**The structure.** The reference keeps sums over blocks of counts, where the block widths are powers of two (a Fenwick tree). A
change touches at most 18 sums. To find a position, start with a block that is half the range. If the times in it do not reach the position, skip the
block and remember how many you passed. Then try half the width. After 17 steps one time is left. The middle is just one of the
positions, so one structure serves all calls.

**Cost.** Every call takes O(log r) for a range of `r` possible times, however many times are stored and wherever the middle moves. The
memory is two arrays of about 131,000 numbers. Blocks of a single width, about 300 blocks of 300 or so times each, are easier to write.
A question then takes a few hundred steps, which is fast enough here.

**Traps**

- Removing all equal times instead of one, or changing a total when there was nothing to take back.
- Counting positions from 0 in one method and from 1 in another. A position can also be negative.
- The total passes 32 bits, and so can the count of a single time.

**Worth saying out loud.** "My cost depends on the range of the times and not on how many there are." For any 64-bit number, a balanced tree of the different times, which stores the total count below each node,
gives the same answers in O(log n).
