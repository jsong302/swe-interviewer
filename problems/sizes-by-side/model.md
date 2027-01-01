# Model answer

**Line 1: `[100, 300] [250, 50] [100, 300]`.** The default list of `note` is created once, when `def` runs. The first and third calls pass no list, so both add to that one and return it. `a` and `c` are two names for the same list, and `a` shows the 300 that was added later. `b` is a separate list, and `note(50, b)` adds to it.

**Line 2: `800`.** The default for `lot` was also worked out when `def` ran, and `lot` was 2 then. Setting `lot` to 10 afterwards changes the global name, not the stored default. The sum of `a` is 400, times 2.

**Line 3: `[[4, 5], [0, 5, 7], [4, 5]]`.** `[[0, 0]] * 3` makes one inner list and three references to it. Writing 5 is visible in all rows. Then `hours[1] + [7]` builds a new list from `[0, 5]`, and only row 1 refers to it from now on. Writing 4 through row 2 is still visible in row 0, but not in row 1.

**Line 4: `{'buy': [30], 'sell': [10, 20, 40]}`.** `dict.fromkeys` gives every key the same list. 10 goes in through one key, and 20 through the other, because `+=` extends a list in place. Then `"buy"` gets a new list of its own. 40 goes into the old one.

**The rule behind all four.** Storing an object, passing it, or repeating a list that holds it does not copy the object. Changing a list is seen through every reference to it. Giving a name or a place another list is seen only there.

**In production.** One client's orders appear in another client's report. Tests with one call, or one row, pass.

**How to avoid it**

- Use `sizes=None`, and create the list inside the function.
- Build rows with a comprehension: `[[0, 0] for _ in range(3)]`.
- Use `{side: [] for side in sides}`, or `collections.defaultdict(list)`.
- A number is safe as a default, because it cannot change. So is a tuple, if nothing inside it can change.
