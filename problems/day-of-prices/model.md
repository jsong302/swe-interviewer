# Model answer

**`tidy` changes the caller's array.** A slice such as `prices[start:end]` is a view: a new array object over the same memory. `part[part < 0] = 0` has its brackets on the left, so it writes into that memory. The second study therefore reads different prices. Use `prices[start:end].copy()`, or say clearly in the name and documentation that it writes in place.

A view also keeps the whole original alive. Ten entries of a day hold all 200 MB of it.

**`above` does not.** Indexing with an array of true and false values always makes a copy, even if every entry is chosen. A slice needs only a start, a step and a length, but the entries chosen by a condition can lie anywhere. `chosen -= level` changes only the copy. The result is right.

**`traded_value` can be wrong.** `int32` times `int32` gives `int32`, whose largest value is 2,147,483,647. The largest product here is 100,000,000,000. For arrays, numpy wraps around without a warning. Summing in a larger type does not help, because the products are already wrong. Widen first: `np.multiply(prices, quantities, dtype=np.int64)` or `prices.astype(np.int64) * quantities`. The total is at most 5 × 10^18, which fits in `int64` with less than a factor of two to spare.

**Why it is fast.** The values lie side by side, all of one known type. Numpy multiplies first and sums afterwards. Each step checks the types once, then runs a compiled loop that uses the processor's caches well and can often handle several values per instruction. A Python loop makes an object for each value it reads, looks up how to multiply it, and makes another for the result, 50 million times.

**When it is not.** Small arrays, arrays of type `object`, and long expressions that create many large temporary arrays. Here the `int64` product alone takes 400 MB. Work in blocks of, say, 100,000 entries to avoid that.

**Finding it.** `np.shares_memory(a, b)` answers the first question. In tests, set `prices.flags.writeable = False`, and the hidden write raises an error.
