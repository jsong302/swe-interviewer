# Model answer

**`start` comes first.** Calling a function that contains `yield` runs none of its body. It returns a generator. The expression in round brackets is a generator too. Python fixes its first source, `rows`, at once, but checks the condition only when a price is asked for.

**`open 4`.** `next(picked)` asks `rows` for a price, and now the body of `read` starts. The list already holds the 7, so its length is 4.

**`9`.** The condition reads the global `least` each time, and it is now 8. So 4 and 6 are passed over, and 9 is the first match. They have been read, all the same.

**`close`, then `[7, 3]`.** `rows` is the same generator that `picked` reads from. It stands after the 9. The loop inside `read` walks along the live list, so it also meets the 3 that was added later. `list` must reach the end before `print` can show anything, so `close` appears first.

**`[] 0`.** Both are used up. A finished generator raises `StopIteration` at once, and `list` and `sum` treat that as an empty stream. `close` is not printed again.

**In production.** The second report that reads the same generator is empty, and nothing fails. A total of 0 looks like a quiet day. Errors move as well: a missing file is reported where the first row is read, not where `read` was called.

**How to avoid it**

- Make a list when several readers need the data and it fits in memory.
- Otherwise pass something that can start again: an object whose `__iter__` makes a new generator each time.
- Do checks in an ordinary function that then returns the generator, so that bad input fails at the call.
- Pass values such as `least` to a function as arguments instead of reading a global that may change.
