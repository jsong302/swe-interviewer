# Model answer

**The idea.** One object is responsible for one order. Its destructor gives the order back, so no path through the program can forget it: neither an early `return` nor an exception. Everything else in the class protects one rule: exactly one owner knows the order.

**The pieces.**

- **Destructor.** Gives the order back, if there is one.
- **Copying.** Deleted. Two owners of one order would give it back twice. Declaring the move operations already stops the compiler from providing copies, but saying it is clearer.
- **Move constructor.** Takes the pointer and leaves null in the source. The source still runs its destructor later, and must then have nothing to do.
- **Move assignment.** The owner may already have an order, which must go back first. Then take the new one and empty the source.
- **An owner moved to itself.** Giving back first would lose the order. Either compare the addresses, or take the pointer out of the source into a local variable before giving anything back.

Both move operations should be `noexcept`: they only pass a pointer on, or give an order back, and neither may fail. If the move constructor could throw, a `std::vector` of owners could no longer promise to stay unchanged when it fails while growing.

**Traps.** Swapping the two pointers in the move assignment is a common short form. It never leaks, but the old order lives on in the source until that is destroyed, and here the source must be empty. Another is to look only at `faults`: an order that is never given back raises no fault.

**In production.** A leak from a pool is slow and quiet. Export the number of orders that are out, and compare it with the number of open orders.

**Cost.** The class is as large as one pointer. Beyond that, it costs a check for null.

**Worth saying out loud.** "In real code I would use `std::unique_ptr` with a small deleter type that returns the order. It has all these rules already. And the pool must outlive every owner."
