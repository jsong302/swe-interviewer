# Model answer

**Three layers.** `@at_most(3)` is two calls. Python calls `at_most(3)` first, and then calls the result with the function. So `at_most` takes the limit and returns the decorator. The decorator takes the function and returns the replacement. The replacement runs at every call.

**Where the count lives.** It belongs in the middle layer, which runs once for each decorated function. The inner function changes it, so it needs `nonlocal`. Without that, `+=` makes `succeeded` a local name and the first call fails with `UnboundLocalError`. A count at module level would be shared by every function.

**The order of steps.** Check the limit, call, count, return. An exception from the function skips the counting and reaches the caller with its own type and traceback. No `try` is needed. Counting first uses up the allowance on calls that did nothing.

**Being invisible.** Take `*args, **kwargs` and pass both on. Return the result, even if it is 0 or `None`. `functools.wraps` copies the name, the docstring and other details, and stores the original in `__wrapped__`. Without it, every limited function has the same name in logs, profiles and the help text.

**What it does not do**

- It is not safe with threads. Two threads can both pass the check before either counts. A lock around the whole call is simple, but makes the calls wait for each other. The other way is to reserve a place under a lock before the call, and give it back if the call fails.
- On a method, the count belongs to the function in the class, so all objects share it.
- On an `async def` function, the call returns a coroutine at once and always "succeeds". It needs its own version that awaits the result.
- The count starts at 0 again when the process restarts. A real trading limit must not depend on that.

**Worth saying out loud.** "Which counts as a call: an attempt, or a success? For a risk limit I would ask, because an order that timed out may still have reached the exchange."
