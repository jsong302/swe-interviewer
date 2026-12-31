# Model answer

**Line 1: `[0, 0, 0]`.** A nested function does not copy the variables around it. It keeps a link to the variable `level` and reads it when it is called. By then the loop has ended and `level` is 30 for all three rules. 25 is below 30.

**Line 2: `[1, 1, 1]`.** The second call of `make_rules` has its own `level`, which ends at 10. Each rule counts one hit. They do not share a count, because the inner `def` ran three times, and a default value is created each time its `def` runs.

**Line 3: `[3, 2, 2]`.** `two[0](15)` adds one more hit to the first rule only. Then each rule gets another.

**Line 4: `10 10 1`.** The outer `def` ran once, so there is one default list for `checked`. The first two calls share it: `log_one` and `log_two` are the same object. It holds 3 + 3 + 1 + 3 = 10 prices. The third call passed its own list, which holds one.

**The two rules behind it.** Default values belong to the function object and are created when `def` runs, not when the function is called. Variables of an enclosing function are looked up when the inner function runs.

**In production.** Every alert uses the limit of the last symbol in the configuration, and with one symbol in the test nobody notices. The shared default grows for as long as the process runs, and mixes data from callers that know nothing of each other.

**How to avoid it**

- Use `checked=None`, and create the list inside the function when it is `None`.
- Bind the level early: `def rule(price, level=level)`, `functools.partial`, or a small function that takes `level` and returns the rule. A class with two attributes is often clearer.
- Turn on the linter rules for both mistakes. Flake8-bugbear calls them B006 and B023.
