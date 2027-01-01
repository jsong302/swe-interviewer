# Model answer

**Line 1: `50 []`.** `MOST` is a `static final int` with a constant value, so the compiler writes 50 into `main`. That does not run the static parts of the class, so the log is empty.

**Line 2: `EQ 10 3 [a, b, c, null 0 3, d, EQ 10 3]`.** The first `new` makes Java initialize the class. Static parts run once, the parent first: `a`, then `b`. Then the object is built:

1. All fields hold their default values: `null`, 0 or false.
2. The constructor of `OrderSession` first calls that of `Session`. Java inserts the call.
3. The fields of `Session` get their values: `c`. Then the body of its constructor runs. It calls `state()`.
4. The object is already an `OrderSession`, so its `state` runs. Only `tries` has its value yet: `null 0 3`.
5. Now the fields of `OrderSession` get their values: `d`. At last the body of its constructor runs: `EQ 10 3`.

**Line 3: `FX 10 3 [c, null 0 3, d, FX 10 3]`.** The static parts do not run again.

**In production.** The early call often throws a `NullPointerException` far from its cause. Or it throws nothing. A limit is read as 0, or a session registers under the name `null`. Marking the field `final` does not help: here the method would still read `null`.

**How to avoid it.** A constructor should call only methods that are private, static or final, and that read only what is already set. Pass values up as arguments, or let a static method build the object completely and then start it. From Java 25, a constructor may set its own fields before it calls `super(...)`, but only those without a value in their declaration: `desk`, not `lots`.

**Two more things.** A constant is copied into every class that uses it. If `MOST` changes and only its own file is compiled again, old callers still use 50. If a static part throws an exception, the first user gets an `ExceptionInInitializerError` around it. An `Error` arrives as it is. Later users get a `NoClassDefFoundError`.
