# Model answer

**What the map promises.** Each single call on a `ConcurrentHashMap` is safe, and a `get` sees the last finished update of that key. The map promises nothing about a sequence of calls. Between `getOrDefault` and `put`, other threads can do anything.

**What went wrong.** Two threads read 99, both pass the check and both write 100. Now 101 orders are open and the count is one too low, so the limit is broken again later. `close` has the same gap. Two threads read 5 and both write 4, although two orders ended. Repeat this and a client with nothing open is refused.

**The second fault.** The sets are plain `HashSet` objects. `computeIfAbsent` creates each one safely, but `add` and `remove` run outside the map, on several threads. Ids can get lost, or the set can break inside.

**A better version.** Keep one fact in one place: a map from client to the set of open ids. Its size is the count, so the two can never disagree. Do the check and the change inside `compute`, which runs as one step for its key:

```java
boolean[] added = {false};
ids.compute(client, (c, open) -> {
    Set<Long> set = open == null ? new HashSet<>() : open;
    if (set.size() < MOST) added[0] = set.add(orderId);
    return set;
});
return added[0];
```

`close` uses `computeIfPresent`, and returns `null` for an empty set, which removes the entry. Anybody who reads a set must do so inside such a call too.

**The cost.** While the function runs, updates of the same key wait, and so may updates of other keys that share its bin. So it must be short, must not wait for anything, and must not touch other entries of the same map.

**Other good answers.** A lock for each client, or all orders of one client on one thread. The second needs no locks, but one busy client delays the others on its thread. `merge` alone adds without checking the limit.

**In production.** Compare the counts with the orders that are really open, and alert on any difference.
