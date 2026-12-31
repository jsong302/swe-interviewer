# Model answer

**First group: `3`, then `+a +b -b -a 3 +a +b -b -a 3 +a +b -b -a end`.**

- Order 3 is added, and the log gets `3`. Steps are left in the opposite order to entering them, because `with A, B:` means a `with B` inside a `with A`.
- Order -1 raises `KeyError`. Step `b` is asked first. It handles `KeyError`, returns a true value, and the exception is over. Step `a` is left as if nothing had happened. The program goes on after the `with` block, so the log gets `3` again.
- Order 0 returns from inside the block. Python works out the value first, 3, then leaves `b` and `a` and runs `finally`. Adding 100 to `done` changes the variable, not the value that is already on its way out.

**Second group: `104`, then `+a +b -b -a 4 +a +b -b -a stop end`.**

- Order 60 raises `RuntimeError`. Neither step handles it, so both are left and it reaches the `except`. That is outside the loop, so order 5 is never seen.
- `finally` adds 100. This time the function goes on to the last line and returns 104.

**In production.** Two faults follow from these rules. A context manager that returns a true value by accident, for example the result of a cleanup call, hides every error in its block. A `finally` that corrects a total has no effect on a `return` that came earlier.

**How to avoid it**

- Let `__exit__` return a true value only for named exception types. Without a `return` it gives `None`, and the exception goes on.
- Use `contextlib.suppress(KeyError)` when hiding is the whole purpose, since the name says so.
- Never put `return` in `finally`. It throws away the exception in flight. Python 3.14 warns about it.
- Work out the result before the `return`, and keep `finally` for releasing things.
