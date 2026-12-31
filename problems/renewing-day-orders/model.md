# Model answer

**What is wrong.** The loop changes the list while it walks through it, and that breaks two assumptions.

- **Removing.** `erase` moves every later order one place forward. The next order is now at position `i`, but the loop goes on to `i + 1`. An ended order that follows another one is never looked at.
- **Adding.** A renewed order goes to the back, and each `erase` then brings it forward again. So the loop also reaches the orders that it has just added. Remembering the first size does not help by itself. If the new end has passed already, that order is renewed a second time in the same call.

**The fix.** Decide first, and change afterwards. One pass collects the renewed orders in a separate vector. `std::erase_if` (C++20) then removes the ended ones and returns their number. Last, the renewed orders go to the back.

A loop can also be corrected in place: go to the next position only when nothing was removed, and count the orders looked at, up to the number at the start. Walking from the back is tempting, since removal then skips nothing, but it adds the renewed orders in the wrong order.

**Cost.** Each `erase` in the middle of a vector moves all later orders, so ending many orders in one call costs a multiple of the length of the list. `std::erase_if` goes through the list once.

**The language rule behind it.** This version uses positions, so it is wrong but not undefined. Iterators or references would be worse. In a vector, `erase` makes iterators and references from that place onwards invalid, and `push_back` makes all of them invalid when the vector has to grow. Using one afterwards is undefined behaviour. A range-based `for` hides iterators, so adding or removing inside it has the same problem.

Other containers have other rules. In a `std::list` or a `std::map`, only iterators to the removed element become invalid, and `erase` returns the next one.

**A good test.** Two ended orders side by side, and one that is renewed into the past.
