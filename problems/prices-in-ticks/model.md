# Model answer

**Equality and hash must agree.** A dictionary looks at the hash first, and calls `__eq__` only for entries whose hash is the same. The class compared cents but hashed `(ticks, step)`. So 10 × 5 and 5 × 10 were equal, and still became two keys. Hash the same value that `__eq__` compares: `hash(self.cents())`. The rule works in one direction only. Equal objects need equal hashes, but different objects may share one.

If a class defines `__eq__` and no `__hash__`, Python sets `__hash__` to `None`, and its objects cannot be keys at all.

**The order must agree too.** `__lt__` compared the step before the ticks, so 30 cents in steps of 1 came before 20 cents in steps of 10. `sorted` uses only `<`, so that alone broke the book.

**All comparisons.** Python can answer `a > b` by asking `b < a`, but it never builds `<=` from `<` and `==`. Write the missing methods, or use `functools.total_ordering`, which derives them from `__eq__` and one of the others. The derived methods are a little slower, but `sorted` calls our own `__lt__` and does not pay for that.

**Other types.** Return `NotImplemented`, not `False`, for an unknown type. Python then asks the other object. If neither side knows an answer, `==` falls back to identity and gives `False`, and `<` raises `TypeError`, which is what you want for `price < 5`.

**Keys must not change.** If `ticks` changes while the price is in a dictionary, its hash changes, and a lookup may no longer find the entry. Make the object read-only. A frozen dataclass does that, but its generated `__eq__` compares the fields one by one, so it would call these two prices different. It fits well if you store only the cents.

**Whole numbers** matter here. With floating-point numbers, `0.1 * 3 == 0.3` is `False`, so prices that should be equal may differ.

**Worth saying out loud.** "Which value is this object? Equality, hash and order must all use that one."
