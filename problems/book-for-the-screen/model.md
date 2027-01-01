# Model answer

**What is shared.** The book has four layers that can change: the sides, the prices of one side, the list of orders at one price, and the order itself. `dict(levels)` makes a new dictionary, but it copies only the references in it. The lists and the orders are still those of the book. This is a shallow copy.

**Why it looked right.** A new price appears only in the book's own dictionary. An order added at an old price goes into a shared list, and a trade changes a shared order. Both are visible in old snapshots. It works the other way round too: a screen that writes to its snapshot writes to the book.

**The repair.** Make every layer new, down to the order. The values inside an order are a string and a number. They cannot change, so sharing them is safe.

`copy.deepcopy(self.sides)` is also correct, and much shorter. In a test on CPython 3.11 to 3.14 it took 10 to 19 times as long, because it checks every object that it meets and remembers what it has copied.

**Do not go too far.** `orders` and `sides` refer to the same order on purpose: `trade` finds it by id, and the change appears under its price. Replacing the order in one of the two places breaks the next trade.

**The cost.** A full copy takes time and memory in proportion to all open orders. Ways to pay less:

- Copy only the best ten prices, if the screen shows no more.
- Agree with the screens on orders that nobody can change, such as tuples. A trade then replaces an order, and snapshots can share the others. Today each screen needs its own dictionaries.
- Keep the last snapshot until something changes. This is safe only if nobody may write to a snapshot.

**Threads.** Copying is many steps. If another thread changes the book meanwhile, the picture may mix two moments, or the loop over a dictionary may stop with a `RuntimeError`. Use a lock, or let only one thread own the book.
