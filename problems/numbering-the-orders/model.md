# Model answer

```
A 102
B 3 3 5
C 5 4 6 7
D 12 14 0
E 13
```

A lambda is an object of a small class, written by the compiler. A value that it captures becomes a member. What it captures by reference stays outside.

**A.** `price` was copied when the lambda was created: 100. `fee` is a reference, so the call sees its new value: 2.

**B.** `id` is a member of the function object. Two calls bring it to 2. Then `first` gets a copy of `next`, and `second` gets a copy of `first`. Two calls bring the one in `first` to 4. So `next` returns 3, `second` returns 3, and `first` returns 5.

**C.** `twice` takes a `std::function` by value, so `next` is copied into it. The copy counts 4, 5: the result is 5. `next` itself still stands at 3, so its next call returns 4. `std::ref(next)` passes a small object that refers to `next`. Now the two calls count 5 and 6 on the original, and the call after that returns 7.

**D.** Each function in the vector has its own `total`, copied when it was 10. The loop uses `auto&`, so it calls the stored functions and not copies: 11 and 12. The next calls return 11 + 1 and 12 + 2. `total` in `main` is still 0.

**E.** `sent` is captured by reference, so all copies count in the same variable: 2 + 2 + 3 + 2 + 1 + 2 + 1 = 13.

**In production.** A callback that counts is passed to a library, which copies it. The copy counts, and the original stays at zero. If state must be shared, keep it in one object that clearly owns it, and capture a reference or a shared pointer to it. A reference must not outlive its variable. Here all end with `main`.

**`mutable`.** The call operator of a lambda is `const` unless you say otherwise, so it may not change its own members. `sent` is an object outside.
