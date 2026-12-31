# Model answer

**Line 1: `5 1 2`.** Reading `self.refused` looks in the object, then in its class, then in the parents. Assigning writes to the object only. `b` read 0 from the class and stored 1 on itself. So did `c`, whose limit is 50. `a` never refused an order, so it has no count of its own and shows whatever the class says now: 5. Then `Desk.limit` becomes 200. `b` accepts 120. `c` still finds 50 in `Options` first, refuses again and has 2.

**The lists.** `self.orders += [size]` does two things. It extends the list in place, and it stores that same list on the object. While `a` and `b` send orders, there is one list, the one created with the class: 80 from `a`, 120 from `b`. Both now also refer to it directly.

`Desk.orders = []` puts a new list on the class. `a` and `b` keep the old one, so `a.send(10)` is visible through both.

**Lines 2 and 3: `[80, 120, 10]`** for `a` and for `b`.

**Lines 4 and 5: `[7]`.** `d` starts with the new list on the class and extends it. `c` never had an order accepted, so it has no list of its own and finds the same one.

**In production.** The number looks right and the list looks wrong, although both lines use `+=`. A number cannot change in place, so `+=` makes a new one. With lists, orders of one desk appear on another, and tests with a single object pass.

**How to avoid it**

- Create all state that changes in `__init__`: `self.orders = []`.
- Keep only constants on the class, and use a tuple rather than a list there. `typing.ClassVar` states the intention.
- A dataclass refuses a plain list as a default with a `ValueError`, and asks for `field(default_factory=list)`.
