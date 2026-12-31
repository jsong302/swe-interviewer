# Model answer

**The idea.** Allocate all slots once and treat them as a circle. Two numbers describe the queue: the slot of the oldest price, and how many prices are waiting. The price with `k` older ones in front of it is in slot `(oldest + k) % capacity`.

So `push` writes at `k = size`, `pop` reads at `k = 0`, and `ago(n)` reads at `k = size - 1 - n`, after checking that `n` is smaller than the size. No price ever moves.

**Why keep the size.** With only a read position and a write position, "both are equal" means empty and also full. You could also allocate one slot more and leave one unused, or let both positions keep counting and take the remainder only when a slot is used. That is safe with 64 bits, which never run out in practice. A smaller unsigned counter wraps round, and then the slots stay right only if the capacity is a power of two.

**The language trap.** Positions are usually `std::size_t`, which has no sign. Going back from the newest price with `(next - 1 - n) % capacity` goes below zero after a wrap and becomes a huge number, near 2^64 on our systems. Its remainder is right only when `capacity` is a power of two. With 4 slots every test passes, and with 3 it reads the wrong price. Counting forward from the oldest avoids this.

If both sides are `int`, the remainder of a negative number is negative or zero, and a negative one reads outside the vector.

**Other traps.** `ago` must compare with the number of prices waiting, not with the capacity, or it returns prices that were already removed.

**In production.** If the capacity is always a power of two, `position & (capacity - 1)` replaces a slow division. The compiler does this by itself only when it can tell, usually from a constant. For a live feed, ask what "full" should mean. A late strategy may prefer the newest price of each symbol. Count the refusals and raise an alarm.
