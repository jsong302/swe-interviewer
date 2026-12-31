# Model answer

**The order of events.** The resources are opened from left to right. When the block ends, for any reason, they are closed in reverse: B, then A. Only then does the `catch` block run, and `finally` comes last. So `close` has been called on both lines before the error is handled.

**Three exceptions, one arrives.** The block throws `send`. Closing B throws too, but Java does not replace the first exception. It attaches the new one to it, where `getSuppressed` finds it. A is still closed, and its exception is attached as well. This gives `send [B, A]`.

**The last line is 2.** `return lots` works out its value first and puts it aside. Then `finally` runs and changes the variable, but not the value put aside. This would be different for a change inside an object: the caller gets the same object and sees the change. A `return` inside `finally` is worse. It replaces the first value, and it also throws away any exception that is on its way.

**Other cases worth knowing.**

- If only the closing of B and A fails, the exception from B arrives, with the one from A attached.
- If B cannot be opened, the block never runs, but A is closed.
- A resource that is `null` is not closed, and that is not an error.

**In production.** With the old form, `try` and then `close()` in `finally`, a failure while closing replaces the real one. The log then says that the line could not be closed, and the reason why the order failed is gone. A stack trace printed in the usual way lists the attached exceptions under "Suppressed". A log that writes only `getMessage()` loses them.

**How to avoid trouble.** Use this form for everything that must be closed. Declare each resource by itself, so that one that was opened is not lost when wrapping it fails. Never return or throw from a `finally` block.
