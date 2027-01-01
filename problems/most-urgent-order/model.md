# Model answer

**What a heap compares.** `heapq` compares entries with `<`. Tuples are compared from left to right, and the next part only counts when the parts before it are equal. Here the third part is the order. For two different dictionaries Python has no `<`, so it raises a `TypeError`.

**Why it took days.** The second part should settle every tie, but the length of the heap is not unique. It falls after each `take`. Put, put, take, put: the second and the third order both get the number 1. The error only comes if both have the same urgency and the heap compares them.

**Why orders are overtaken.** After several calls of `take`, a new order can get a smaller number than one that is still waiting.

**The repair.** Give each entry a number that only ever grows, for example from `itertools.count()`. No two entries have the same one, so Python never compares the orders. It is also the rule for ties: first in, first out. A heap alone promises nothing about equal entries.

Each call takes a number of steps that grows with the logarithm of the size. A heap of the urgencies in use, with a `deque` of orders for each, also works and needs no number.

**What does not work**

- The arrival time. Two orders may share a millisecond, and an order that is put back must go behind the others.
- The id as the last resort. It stops the error and keeps the wrong sequence, so nobody notices.
- Comparing only the urgency, with a method `__lt__` on a small class. No error, but ties come out in any sequence.

**Cancelling.** Finding an entry in the middle means looking at all of them. Mark the order as cancelled in a set or dictionary, and skip it when it comes up.

**Threads.** Put a lock around both methods, or use `queue.PriorityQueue`. It has the lock, but it needs the same number.

**Worth saying out loud.** "An entry in a heap must decide every tie before Python gets to the payload."
