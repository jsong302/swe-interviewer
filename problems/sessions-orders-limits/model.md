# Model answer

**Why memory grows.** The session holds a `shared_ptr` to each order, and each order holds one to the session. When the order thread lets go, the orders still keep the session alive, and the session keeps the orders alive. No count reaches zero, so no destructor runs.

**The fix.** Decide who owns whom. The session owns its orders: `std::vector<Order>`, or a vector of `std::unique_ptr<Order>` if their addresses must not change. An order only refers back. A plain `Session*` is enough while orders never outlive their session. If they can, use a `std::weak_ptr`: `lock()` gives a shared pointer, or an empty one if the session has gone.

**Why it crashes.** `accept` copies `limits_` while `setLimits` assigns to it. The counters in the control block are safe between threads. The `shared_ptr` object itself is not: using *different* shared pointers to one object is fine, but reading and writing *the same one* is a data race, which is undefined behaviour. `accept` may then use limits that have just been freed.

Guard the copy and the assignment with a mutex. C++20 also has `std::atomic<std::shared_ptr<T>>`, but not every standard library offers it, so check yours. The local copy in `accept` is right: it keeps the old limits alive until the check is done.

**What each costs.**

- `unique_ptr`: normally the size of a plain pointer, with no counting. It can be moved but not copied. The first choice.
- `shared_ptr`: usually two pointers, plus a control block. Copying one normally adds 1 to a shared counter, and destroying it takes 1 away. In a program with threads, this is usually done with atomic operations. Pass `const std::shared_ptr<Session>&`, or `Session&`, when the function does not keep it.
- `weak_ptr`: usually the same size. It does not keep the object alive, but it keeps the control block. `std::make_shared` normally puts both in one allocation, so that memory is freed only when the last `weak_ptr` has gone too.

**How to find them.** Count the live sessions and compare with the clients logged in. LeakSanitizer can report the circle, and ThreadSanitizer the race.
