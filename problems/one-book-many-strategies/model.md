# Model answer

**Virtual.** The call loads a pointer to the function table from the object, loads the function's address from the table, and jumps to it. When the processor predicts the jump correctly, that is a few cycles. The larger costs are around it:

- The compiler usually cannot inline the function, so it cannot simplify the code on both sides together.
- If the types change from call to call, the jump is often predicted wrongly, at roughly 10 to 20 cycles each time.
- The objects are reached through pointers. One cache miss costs more than the call.

The compiler can call directly when it knows the real type, for example through a `final` class.

**Template.** The type is fixed when compiling, so the call can be inlined. In return, each book works with fixed types. Build time and code size grow. Choosing a strategy from a configuration file still needs one run-time choice, made once at the start.

**`std::variant`.** The list of types is closed. The objects can lie next to each other in a vector, but each takes at least the space of the largest type, plus a type marker, and adding a type means recompiling every user. `std::visit` still has to choose at run time, so a mix of types can still be predicted wrongly. Depending on the library and the compiler, it becomes a `switch`, a table of function pointers, or no jump at all for tiny functions. Look at the machine code.

**Which one.** Keep virtual when strategies come from outside or do real work: against 2 microseconds of work, a few nanoseconds are invisible. Use a template when the function is tiny and the type is fixed. Use a variant for a small, stable set of types.

**How to measure.** Time the whole path with recorded market data and the real mix of strategies. Compare the median and the 99th percentile, and count mispredicted branches and cache misses, for example with `perf stat`. In a loop over one strategy, nearly every jump is predicted correctly, so it hides this cost.
