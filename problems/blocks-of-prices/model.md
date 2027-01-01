# Model answer

**What the compiler does today.** It copies and moves each member alone. For a raw pointer that means copying the address. So two blocks share one piece of memory. Add only a destructor, and after a copy the same memory goes back twice. A class that owns something raw must say how it is destroyed, copied and moved, or forbid copying and moving. This is the *rule of five*.

**The five.**

- **Destructor.** Gives the memory back. This pool ignores a null pointer.
- **Copy constructor.** Takes new memory of the same size, then copies the prices.
- **Move constructor.** Takes over pointer and size, and leaves null and 0 in the source, whose destructor still runs later.
- **Copy assignment.** Make a complete copy first, and then move it into place. If taking memory throws, the old prices are still there.
- **Move assignment.** Give the old memory back, then take over. Check for a block that is moved onto itself: otherwise it gives back its own memory.

One assignment that takes its parameter by value and swaps can replace the last two.

**Why `noexcept` matters.** When a vector carries its blocks over and one of them throws, the vector must be left as it was. So the usual libraries move only if the move constructor is `noexcept`, or if the type cannot be copied. Otherwise they copy, without a warning. That is slow, and taking memory can itself fail.

**Cost.** A copy takes memory and copies every price. Move construction copies two pointers and a number, however large the block is. Move assignment must also give the old memory back, at whatever cost the pool has.

**In production.** The sign is prices that change for no reason, or a crash far away from the mistake.

**Better still.** With a `std::vector<int>` inside, the compiler's versions do nearly everything. Only a block moved onto itself needs a check, because its vector may end up empty. And if nobody should copy a block, delete the copies.
