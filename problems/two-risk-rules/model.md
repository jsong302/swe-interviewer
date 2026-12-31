# Model answer

**Lines 1 and 2, from creating `night`.** The constructor of `Rule` runs first. While it runs, the object is only a `Rule`, so the virtual call reaches `Rule::print`: `Rule 100`. Then the constructor of `NightRule` runs. Now the object is a `NightRule`, and it prints `NightRule 10`.

**Line 3, `night.print()`.** The compiler sees a `NightRule`, and so does the program: `NightRule 10`.

**Line 4, `night.report()`.** Inside `report`, the compiler sees a `Rule`. A default argument is filled in by the compiler, from the type that it sees: 100. The function is chosen when the program runs, from the real type: `NightRule::print`. Together they give `NightRule 100`, a line that neither class seems to contain.

**Line 5, `rules[0].print()`.** The vector holds `Rule` objects. Putting `night` in it copies only the `Rule` part, which is called *slicing*. What is in the vector is a plain `Rule`: `Rule 100`. Making the copy prints nothing, because the compiler's copy constructor does not call `print`.

**Line 6, `same.print(5)`.** The call goes through a reference, so nothing is cut off. With an argument given, there is no default to choose: `NightRule 5`.

**In production.** The mixed line is the dangerous one. The strict rule runs with the loose limit, and a test that calls it directly passes. Slicing is similar: the night rule was added to the list, but never acts.

**How to avoid it.**

- Do not give virtual functions default arguments. Let a public, non-virtual function hold the default and call the virtual one. Or make the limit a member, set by the constructor.
- Keep rules of different kinds as `std::unique_ptr<Rule>`. Deleting the copy operations of a base class makes slicing a compile error.
- Do not call virtual functions from a constructor. If `print` were pure virtual, the vector of `Rule` would not compile. Without the vector, the call in the constructor would be undefined behaviour: often the program does not link, or it stops when it runs.

Compilers mostly stay silent about this code by default. Tools such as `clang-tidy` have checks for these habits.
