# Model answer

**Line 1: `[0, 10, 20] 13`.** A class body runs from top to bottom, and its names become attributes. The first `range(size)` of the comprehension is worked out directly in the class body, where `size` is 3. The rest of a comprehension behaves like a nested function, and a nested function does not look into a class body. So `size * n` finds the global 10. In `total`, the plain `size` is the global 10, and `self.size` is 3.

**Line 2: `([7, 8], 2, 3) 10`.** `note` changes `seen` of `count`, because of `nonlocal`: 1 + 2. The `for` loop leaves `price` at 2. The comprehension has a `price` of its own, which does not touch the other. `note` assigns `size`, so that name is local there, and the global keeps its 10.

**Line 3: `(20, 'none')`.** No exception, so `error` keeps its text.

**Line 4: `UnboundLocalError`.** `except ... as error` uses the same local variable as the first line of `share`. At the end of the block Python deletes it, and the old text does not come back. The name is still local, so Python does not look for it further out. `UnboundLocalError` is a kind of `NameError`.

**Why it is deleted.** An exception refers to its traceback, which refers to the frame with all its variables. Keeping the name would create a cycle, which keeps them all alive until the garbage collector finds it.

**Versions.** In CPython since 3.12, most list, set and dict comprehensions no longer run as a separate function. Everything above stays the same. Visible differences are in tracebacks and in `locals()`.

**In production.** The last one is the dangerous one. The code works until the first error, and then the error handling fails.

**How to avoid it**

- Store what you need under another name: `failure = problem`.
- Do not reuse a global name inside a function or class. Linters can report it.
- In a class body, compute such values in a plain loop or a small function, or after the class.
