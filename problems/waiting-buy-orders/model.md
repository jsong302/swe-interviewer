# Model answer

There are two faults.

**Two orders, one place.** In `add` and `remove`, a `TreeSet` does not ask `equals`. It asks its comparison, and 0 means "the same element". The comparison here knows only price and time. Two clients with the same price in the same millisecond look like one order, so `add` keeps the first, drops the second and returns `false`. The map still holds the dropped order. When it is cancelled, `remove` finds the other client's order and takes that one away.

With this set, the repair is one more step in the comparison: the id. Now only an order compared with itself gives 0.

**An order that changes inside the set.** The set puts an element in its place once, when it is added. `reprice` changes price and time of an order that is already inside. The order stays in its old place, so the list is wrong, and even `cancel` may not find it. Take the order out first, while the old values still hold, then change it and put it back.

With a record for `Order`, it cannot change inside the set at all.

**Another design.** Nothing asks for speed here. A map by id, sorted in `ids` by all three rules, has neither fault. Then `ids` costs n log n, and the other methods take constant time on average.

**Tempting mistakes.** A comparison that never returns 0, such as one that ends in "otherwise 1", keeps all orders in the list. But then `remove` never finds anything.

**The same rule elsewhere.** `TreeMap` and `ConcurrentSkipListSet` work in the same way. A `HashSet` has the matching problem with `hashCode` and `equals`.

**The cost.** With the set, `add`, `cancel` and `reprice` take time that grows with log n, and `ids` goes through all orders. Real order books often keep one queue for each price. Then most operations touch only one queue, which keeps the order of arrival.

**In production.** Nothing fails loudly. Raise an alarm if the map and the set differ in size.
