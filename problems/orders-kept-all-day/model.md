# Model answer

**When it happens.** A `std::vector` keeps its elements in one block. When the block is full, the next `add` allocates a larger one and carries every order over. That is rare, but the one unlucky call pays for all of them.

**Why it copies.** `emplace_back` promises that if it fails with an exception, the vector is unchanged. If a *move* threw halfway, some orders would already have left the old block, and moving them back could throw too. A copy leaves the old block intact. So when the vector grows, it moves only if the move constructor is `noexcept`, or if the type cannot be copied. Here the move constructor does not say `noexcept`, so every order is copied, and each copy allocates memory for its fills.

**The fix.** Mark it `noexcept`. That is true here: exchanging a number and moving a vector into a new one cannot throw. If the moved-from id need not be 0, it is better to declare no copy or move functions at all. The compiler then writes them, and works out `noexcept` from the members.

To keep it fixed:

```cpp
static_assert(std::is_nothrow_move_constructible_v<Order>);
```

If `Order` could not be copied, the vector would use the throwing move and give up the promise.

**The reference from `add`.** It points into the block. After the next growth the block is gone, and using the reference is undefined behaviour. It often seems to work, because growth is rare. Callers should use it at once and not keep it. If they must keep something, give them an index, or use a `std::deque`: adding at its end leaves references valid.

**What `reserve` does.** Called once, early, with a generous number, it avoids growth and keeps references valid up to that number. On a busier day than expected, both problems return. So it is a good addition, but not a replacement for `noexcept`. Calling it before every `add` with the exact size would be worse than nothing, because the block could then grow every time.
