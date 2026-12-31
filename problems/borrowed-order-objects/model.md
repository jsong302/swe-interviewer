# Model answer

**The idea.** One object is responsible for one order. Its destructor gives the order back, so no path through the program can forget it: neither an early `return` nor an exception. Everything else in the class protects one rule: exactly one owner knows the order.

**The pieces.**

- **Destructor.** Gives the order back, if there is one.
- **Copying.** Deleted. Two owners of one order would give it back twice. Declaring the move operations already stops the compiler from providing copies, but saying it is clearer.
- **Move constructor.** Takes the pointer and leaves null in the source. The source still runs its destructor later, and must then have nothing to do.
- **Move assignment.** The owner may already have an order, which must go back first. Then take the new one and empty the source.
- **An owner moved to itself.** Giving back first would lose the order. Either compare the addresses, or take the pointer out of the source into a local variable before giving anything back.

Both move operations should be `noexcept`, because they only copy pointers. Without it, a growing `std::vector` of owners could no longer promise to stay unchanged if something fails.

**Traps.** Swapping the two pointers in the move assignment is a common short form. It never leaks, but the old order lives on in the source until that is destroyed, and here the source must be empty. Another trap is to test only with `faults`: an order that is never given back raises no fault, only a number that stays too high.

**In production.** A leak from a pool is slow and quiet. The pool runs dry in the afternoon. Export the number of orders that are out, and compare it with the number of open orders.

**Cost.** The class is as large as one pointer. After inlining, it costs a check for null and little else.

**Worth saying out loud.** "In real code I would use `std::unique_ptr` with a small deleter type that returns the order. It has all these rules already. And the pool must outlive every owner."
