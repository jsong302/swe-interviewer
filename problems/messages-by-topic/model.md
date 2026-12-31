# Model answer

**The idea.** Store the patterns level by level, as a tree. Patterns that begin alike share a path. `*` and `>` are stored as if they were names. A message then walks down the tree with the levels of its topic. At each node only three children can matter: the one with the name of the level, `*`, and `>`. The first two go one step further. `>` ends the search there, and all its programs get the message.

**Why it is fast.** The walk never meets a pattern that differs at an earlier level. With `d` levels, at most 2 to the power `d` patterns of names and `*` fit. One fewer can end in `>` earlier. For eight levels that is 511, and only if they all exist. The number of steps does not grow with the number of subscriptions.

**The last message.** The third stage is the same question the other way round: one pattern, many topics. So store the topics in a second tree and walk it with the pattern. A name goes to one child, `*` goes to all, and `>` takes everything below. Keep the last message in the node where its topic ends.

**Cost.** `subscribe` and `unsubscribe` take O(d) steps. `publish` takes at most the steps above, and then collects and sorts the programs that fit. `subscribeWithLast` visits at most the topics that begin with the names before the first sign. A step costs O(1) on average with a hash table of children, as in Python, and O(log b) for b children with the sorted maps of Java and C++. The sorted set of programs in C++ costs a logarithm too. Python also sorts the topics it finds. A Python `set` that was once huge stays slow to walk after most programs have left, a Java `HashSet` less so. `OrderedDict` and `LinkedHashSet` only walk what is there.

**Traps**

- Following the name and forgetting `*` when both exist.
- Letting `>` fit no level at all. `prices.>` does not fit `prices`.
- Listing a program once for each of its patterns.
- Removing a node when its last program leaves, although longer patterns still go through it.
- Forgetting topics that are the beginning of others: `a` and `a.b` can both have a last message.
- Keeping a message only if somebody received it, or losing an empty one.

**Another way.** Keep whole patterns in a hash table. Try every form of the topic with `*` in place of some levels, and every such form of its beginnings with `>` at the end. That is short and correct, but always needs all 511 lookups for eight levels.

**Out loud.** A strong candidate asks how many levels there can be, because that number decides the worst case. They also say that the last message and the next one must reach the new program in the right order, so the two steps of `subscribeWithLast` must not be split by a `publish`.
