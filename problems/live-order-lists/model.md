# Model answer

Choose by the question that is asked most often. Here n is the number of entries.

| Attribute | Now | Better | Cost then |
|---|---|---|---|
| `orders` | search by id, search again with `==` in `remove`, close the gap: n | `dict`, id to order | constant on average |
| `seen` | `in` looks at every id: n | `set` | constant on average |
| `to_send` | `pop(0)` moves the rest: n | `collections.deque` | constant, but slow in the middle |
| `expiries` | sort after every add, `pop(0)`: n | `heapq` | log n to add or take |
| `prices` | search: n; range: n, plus sorting | sorted list with `bisect` | find log n, insert n |
| `fills` | add at the end | leave it | constant on average |

**List.** In CPython it is one block of references. Adding at the end is cheap. It must grow now and then, but spread over many calls that cost is constant. Searching by value compares entries one by one. Taking the first one moves all the others.

**Dict and set.** The hash of the key says where to look. Many equal hashes would make a lookup take n steps.

**Heap.** It is a plain list in which no entry is smaller than its parent, so the first one is the smallest. CPython's sort notices what is already in order, so one addition costs about n steps, not n log n. That is still far more than log n.

A cancelled order stays in the heap until its time comes, because `next_to_expire` returns it today. Throwing it out early would change what the method returns, so agree on that first.

**Sorted list.** `bisect` finds both ends of a range in log n steps, and a slice copies what lies between. `insort` still moves entries, but those are small references, moved as one block. With 3,000 prices that is quick.

**Worth saying out loud.** "With ten orders all of this is fine. I would profile first."
