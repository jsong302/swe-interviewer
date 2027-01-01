# Model answer

**What is wrong.** `final` says that a field always points to the same object. It says nothing about the contents of that object. Here the basket, the code that built it and every screen that asked for its lots all hold the same array and the same list. Anybody can change them for everybody.

Three places need a repair.

- **Going in.** The constructor keeps the caller's list and array. Copy both, with `List.copyOf` and `clone`. `Collections.unmodifiableList` is not enough: it is only a view, and the caller still changes the list behind it.
- **Coming out.** `lots()` gives out the real array, and an array cannot refuse a write. So return a copy. The result of `List.copyOf` can be given out as it is, because it refuses every change.
- **`with`.** It writes into the array of the old basket first. Copy, change the copy, and build the new basket from it.

**Copies inside copies.** All these copies are shallow. That is enough here, because a `String` cannot change. If the entries could change, they would need copies too, or better a type that cannot change. `List.copyOf` also refuses `null`.

**What about a record?** A record has final fields and no setters, but its constructor and its accessor for the array do the same as the code here. All the faults would stay until you write both yourself. Its `equals` would also compare the array by identity.

**The cost.** `lots()` copies the whole array for each call. For loops, offer `lots(int at)` for a single value, or an `IntStream`. `List.copyOf` usually does not copy a list again that it made itself, so `with` can share the list of stocks.

**What you gain.** An object that never changes needs no lock. When all its fields are `final` and the constructor does not give out `this`, every thread that sees the object sees it complete.

**In production.** Such a fault shows far from its cause: the check passed, and the sent order differs. A test that writes into everything it gave and got finds it at once.
