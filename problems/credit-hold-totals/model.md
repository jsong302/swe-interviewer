# Model answer

**What is wrong.** The class has a destructor and a copy constructor with work to do, but no copy assignment. The compiler writes one, and it copies only the two members. The old amount is never given back, and the new one is never taken. When both holds are destroyed, the same amount is given back twice, and the other one never.

Because the class declares a destructor and a copy constructor, the compiler does not write any move operations. `std::move` still compiles, but it falls back to copying. The credit is then taken again for an order that only changed lists.

**The rule.** If a class needs its own destructor, copy constructor or copy assignment, it almost certainly needs all three. If moving should differ from copying, it needs the two move operations as well. That is the *rule of five*.

**The corrected class.**

- Copy assignment gives back the old amount and takes the new one.
- The move constructor takes over the amount and leaves 0 in the source, whose destructor then gives back nothing.
- Move assignment gives back the old amount first, then does the same.
- Move assignment also has to survive a move onto itself: without a check, it sets its own amount to 0.

A neat form is to build a copy and move it into place, which reuses the move assignment. For a moment, both amounts are then taken. That is invisible here, but if `take` could refuse, a replacement might fail although it would fit. In that case, give back first, or change the credit by the difference in one step.

**In production.** This kind of fault is a slow drift. A restart cures it. Compare the total regularly with the sum over the open orders. In code, `-Wextra` warns in current g++ and clang when a class relies on this deprecated copy assignment (`-Wdeprecated-copy`).

**Worth saying out loud.** "I would ask whether a hold should be copied at all. If not, I delete the copy operations, and the compiler finds every place that copied by accident."
