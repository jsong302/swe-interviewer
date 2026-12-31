# Model answer

**Understand first.** A value depends on five things: the item's lifetime, its own records, the revisions of those
records, its parents, and the answers the resolver remembers. Most mistakes in this repo come from forgetting one.

**Bug 1, in `history`.** A withdrawal deletes the record together with its revision. When an older message arrives
late, nothing is left to turn it away. The fix is to keep the withdrawal as a record that is marked as withdrawn. It
must not become a record with a null value: null means "ask the parent", and withdrawn means "the record before it
still holds".

**Bug 2, in `resolver`.** A change forgets the remembered answers of the changed item only. Its children, and their
children, keep answers they took from it. Only those asked before the correction are wrong, which is why nobody saw a
pattern. Forgetting direct children is not enough. The simple safe fix is to forget the field for every item. The better
one, seen in task 3, is to remember nothing.

**Versions.** Stamp every accepted message with the version that it made, and stop overwriting. At an old version, the
latest message for a time is the last one with a stamp not above that version. Records are only half of it. `end`
overwrites too, so the lifetime needs its own history. An item that had not been added yet has no value. Parents must be
read at the same old version. Remembered answers must not be used.

**Speed.** Two things look at everything. A history looks at all its records, so keep them ordered by time and search:
a tree in Java and C++, a sorted list with `bisect` in Python. A question then costs about 15 steps for each level of
parents. Withdrawn records stay out of that order. Records arrive late, so adding at the end is wrong.

`find` looks at all items. Keep, for each symbol, every item that ever had it, and let the histories decide which of them
has it at the time asked for. A map from a symbol to one item is the tempting answer. It breaks as soon as a symbol is
reused, corrected, or asked about in the past.

Remembering answers does not help here. The questions are spread over years, and each new record on a product makes the
answers of thousands of instruments worthless.

**Said out loud.** "Before I accept this, does it still work if the withdrawal comes first?" "You changed `history` for
versions. What about `lifetime`?" "I will compare the fast version with the original on random calls."
