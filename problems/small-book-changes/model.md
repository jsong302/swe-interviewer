# Model answer

```
A 12 20 30
B 16 24 34
C 11 30 34
D 27 35
E 100 104 101
```

**The rule.** Here, plain `auto` is deduced in the same way as the template parameter `T` in `cut(T size)`. A reference is dropped, and so is a `const` on the object itself. The result is a new object. `auto&` and `auto&&` make a reference instead. So does `decltype(auto)` when a function returns one.

**A.** `best()` returns a reference, but `a` is a new `int`. `b` is another name for `sizes[0]`, so 10 becomes 12.

**B.** `auto size` copies each element, so the first loop has no effect. In the second loop, `auto&&` is not always an rvalue reference. Here the elements are lvalues, so it becomes `int&`. Each size grows by 4.

**C.** In `cut(b)`, `T` is `int`: the expression `b` is simply an `int` lvalue, and being a reference leaves no trace. The function changes its own copy. With `cut<int&>(b)`, `T` is given and not deduced, the parameter is a reference, and 16 becomes 11. `q` is a copy of the pointer `p`, but both point to `sizes[1]`, so 24 becomes 30.

**D.** `last` is a `const int&`. `left` is a plain `int` with the value 34, because both the reference and the `const` were dropped. It becomes 27. `last` cannot change the size, but shows the later change: 35.

**E.** `auto [bid, ask] = quote` copies the whole object, and the names belong to the copy. So `quote.bid` stays 100 while `bid` is 101. With `auto&`, the names belong to `quote` itself: `high` changes `quote.ask` to 104.

**In production.** There are two typical faults. A loop or a helper changes a copy, and the book is never updated. Or `auto` silently copies a large object in a hot loop, which gives right answers slowly.

**Habits.** Write `const auto&` to read, `auto&` to change, and plain `auto` only when a copy is wanted or the type is small.
