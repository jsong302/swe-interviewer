# Model answer

**What is wrong.** The loop changes the list while it walks through it, and that breaks two assumptions.

- **Removing.** `erase` moves every later order one place forward. The next order is now at position `i`, but the loop goes on to `i + 1`. An ended order that follows another one is never looked at.
- **Adding.** `orders_.size()` is read again in each pass, so the loop also reaches the orders that it has just added. If the new end has passed already, that order is renewed a second time in the same call.

**The fix.** Decide first, and change afterwards. One pass collects the renewed orders in a separate vector. `std::erase_if` (C++20) then removes the ended ones and returns how many there were. Finally the renewed orders are added at the back.

A loop can also be corrected in place: go to the next position only when nothing was removed, and look at exactly as many orders as there were at the start. Walking from the back is tempting, since removal then skips nothing, but it adds the renewed orders in the wrong order.

**Cost.** Each `erase` in the middle of a vector moves all later orders, so ending many orders in one call costs a multiple of the length of the list. `std::erase_if` goes through the list once.

**The language rule behind it.** This version uses positions, so it is wrong but well defined. With iterators or references it would be worse. In a vector, `erase` makes iterators and references from that place onwards invalid, and `push_back` makes all of them invalid when the vector has to grow. Using one afterwards is undefined behaviour, and it often seems to work. A range-based `for` hides iterators, so adding or removing inside it has the same problem.

Other containers have other rules. In a `std::list` or a `std::map`, only iterators to the removed element become invalid, and `erase` returns the next one.

**A good test.** Two ended orders side by side, and one that is renewed into the past.
