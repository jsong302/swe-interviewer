# Model answer

**What is wrong.** The class has a destructor and a copy constructor with work to do, but no copy assignment. The compiler writes one, and it copies only the two members. The old amount is never given back, and the new one is never taken. When both holds are destroyed, the same amount is given back twice, and the other one never.

Because the class declares a destructor and a copy constructor, the compiler does not write any move operations. `std::move` still compiles, but it falls back to copying. A move to a new hold takes the credit again. A move over an old hold uses the faulty assignment. In both cases the source keeps its amount.

**The rule.** If a class needs its own destructor, copy constructor or copy assignment, it almost certainly needs all three. If moving should differ from copying, it must handle that as well. That is the *rule of five*.

**The corrected class.**

- Copy assignment gives back the old amount and takes the new one.
- The move constructor takes over the amount and leaves 0 in the source, whose destructor then gives back nothing.
- Move assignment gives back the old amount first, then does the same.
- It must also survive a move onto itself.

A neat form is to build a copy and move it into place. One assignment that takes its parameter by value and swaps does the same, and serves for moving too. With either, for a moment both amounts are then taken. If `take` could refuse, a replacement might fail although it would fit. Then change the credit by the difference in one step.

**In production.** This kind of fault is a slow drift. A restart cures it. Compare the total regularly with the sum over the open orders. With `-Wextra`, g++ warns about using this generated assignment. Clang needs `-Wdeprecated-copy-with-dtor`.

**Worth saying out loud.** "I would ask whether a hold should be copied at all. If not, I delete the copy operations, and the compiler finds every place that copied by accident."
