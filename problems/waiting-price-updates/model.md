# Model answer

**The idea.** Allocate all slots once and treat them as a circle. Two numbers describe the queue: the slot of the oldest price, and how many prices are waiting. Every other slot follows from these: the price with `k` older ones in front of it is in slot `(oldest + k) % capacity`.

- `push` writes at `k = size`, then raises the size.
- `pop` reads at `k = 0`, moves `oldest` one step on, and lowers the size.
- `ago(n)` reads at `k = size - 1 - n`, after checking that `n` is smaller than the size.

No price ever moves.

**Why keep the size.** With only a read position and a write position, "both are equal" means empty and also full. The other ways out are to leave one slot unused, or to let both positions count up for ever and take the remainder only when a slot is used.

**The language trap.** Positions are usually `std::size_t`, which has no sign. Going back from the newest price with `(next - 1 - n) % capacity` goes below zero after a wrap and becomes a number near 2^64. Its remainder is right only when `capacity` is a power of two. With 4 slots every test passes, and with 3 it reads the wrong price. Counting forward from the oldest never goes below zero. Adding `capacity` before subtracting works too.

With `int` the trap is different: the remainder of a negative number is negative or zero, so the program reads outside the vector.

**Other traps.** `ago` must compare with the number of prices waiting, not with the capacity, or it returns prices that were already removed. A capacity of 1 is a good test.

**In production.** With a power of two, the remainder becomes a cheap bit operation instead of a division. For a live feed, ask what "full" should mean. A strategy that is behind may prefer the newest price for each symbol to a long list of old ones. Whatever is chosen, count the refusals and raise an alarm.
