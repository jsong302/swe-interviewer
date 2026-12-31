# Model answer

**The idea.** Two questions need two structures. A hash map answers "what is stored under this key?". A linked list in order of
last use answers "who has been unused for longest?". The map points at the list nodes, so any use can move its node to the end in
constant time. Java's `LinkedHashMap` in access order and Python's `OrderedDict` are this pair. In C++ you combine
`std::list` and `std::unordered_map`.

**Results that end.** Checking the end only in `get` is not enough. A result that has ended but was used recently would keep its
room, and the store would forget a good one instead. So the results also need an order by end. When the clock moves, take them from its
front until one is still good. The Java and C++ references use a sorted set and remove a result from it as soon as it
leaves the store. The Python reference uses a heap, where old ends stay until they reach the top. Each one is then checked against what
is stored under the key now. To keep memory bounded, the heap is built again when more than half of it must be left over.

**Sizes.** With removal in one place, little changes. Keep the total size, and forget from the front of the order of use until the new result fits.

**Cost.** `get` takes constant time on average. Storing a result and removing one take O(log n) because of the order by end. One call can remove many results,
but each is removed once, so the calls that stored them have paid for it. In Python the same holds for old ends and
for building the heap again: on average a call stays at O(log n). In Java and C++ the memory follows
the number of stored results. In Python it can stay at up to twice the largest number that was ever stored.

**Traps**

- Forgetting that a replaced value counts as a use.
- An old end that removes a newer value of the same key.
- Making room before the old result of the same key is gone. Too much is then forgotten, perhaps even the key itself.
- Comparing two ends by subtracting them in 32 bits, or marking "never" with a time that can really come.
- A result larger than the limit. Without a check, it empties the store and still does not fit.
- In Python, a plain `dict` also keeps its order, but finding its first key again and again gets slow after many removals at the
  front. `OrderedDict` does not have this problem.

**Worth saying out loud.** "The caller passes the time in, so I can test a whole day in a millisecond and get the same result every time." A strong
candidate also asks whether a hit should always count as a use. One long scan over many keys, each read once, can push out everything that is
useful.
