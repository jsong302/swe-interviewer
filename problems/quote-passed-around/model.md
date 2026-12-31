# Model answer

**A: 0 copies, 0 moves.** `latest` returns an unnamed temporary. Since C++17 there is no temporary to move: the object is built directly in `a`. The language guarantees this, whatever the compiler settings.

**B: 1 and 1.** The parameter `quote` is copied from `a`. It is then returned. A returned parameter is moved without writing `std::move`, but it can never be built directly in `b`: leaving out the move is allowed for local variables, not for parameters.

**C: 0 and 1.** The result of `latest()` is built directly in the parameter, as in A. The return still moves it.

**D: 1 and 0.** `std::move` does not move anything. It is only a cast, here to `const Quote&&`: the object may be moved from, but it is still `const`. The move constructor takes `Quote&&` and cannot accept something `const`. The copy constructor can. The code looks like a move and copies.

**E: 6 and 0.** The braces create a list of three `const` quotes, copied from `a`, `b` and `c`. The vector then copies each one out of the list, because it cannot move from `const` elements.

**F: 3 and 6.** `auto quote` copies each element: three copies. Each copy is then moved into the parameter, and moved again when it is returned: two moves for each of three quotes.

**In production.** With a real quote that owns a string or a vector, every copy may allocate memory. That shows up as allocation in a profile, and as occasional slow messages.

- Write `const auto&` in a loop that only reads.
- Do not make a local variable `const` if you mean to move from it.
- To fill a vector, use `reserve` and then `emplace_back` or `push_back(std::move(x))`.
- Take a parameter by value only if you keep it or change it.

A type without a move constructor would still compile, as long as its copy constructor is there. Every move would quietly become a copy.
