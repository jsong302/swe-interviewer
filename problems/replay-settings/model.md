# Model answer

**Why a failure leaves the settings changed.** With `@contextmanager`, the code before `yield` runs on entry, and the code after it on a normal exit. When the block raises, the exception is thrown into the generator at the `yield`. Nothing after that line runs unless the `yield` stands inside a `try`. So the restoring belongs in a `finally`.

`finally` is right rather than `except`. It runs on a normal exit and for every kind of exception, even `KeyboardInterrupt`, and it lets the exception go on. Catching the exception and not raising it again would tell the caller that the replay went well.

**Where the `None` values come from.** `settings.get(name)` gives `None` in two different situations: the value is `None`, or the name is missing. Writing it back creates the name. Use a default that cannot be a real value, such as one private `object()` compared with `is`. Another way is to remember which names existed.

**Why not copy everything.** Clearing the dictionary and putting a full copy back also throws away what the block wrote to other names. It is also risky in a service where others read the same dictionary: for a moment it is empty.

**Nesting** needs no extra code. Each block remembers what it found, and blocks are left in the opposite order.

**Limits to mention**

- The old value is remembered, not copied. If it is a list and the block appends to it, the change stays.
- The dictionary is shared, so all other threads and tasks see the temporary values as well. In a live service it is better to pass a separate settings object to the replay. `contextvars` is another choice when every task needs its own value.
- As a class, `__enter__` stores the old values, and `__exit__` puts them back and returns nothing, so the exception goes on.

**Worth saying out loud.** "The way out after an error is the one that nobody tests, so I would write that test first."
