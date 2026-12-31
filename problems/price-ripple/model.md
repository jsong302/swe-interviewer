# Model answer

**The idea.** Two things have to be right: the order in which nodes decide, and the work done for each update.

**Order.** The links have no loops, so the nodes can be put in one fixed order with every node after all its
sources (a topological order). Work it out once. During an update, keep the nodes that still have to decide in a
priority queue by their place in that order. The next one out can no longer be affected by anything still waiting, so
it decides once, on complete information.

**Work.** Keep each node's value up to date at all times. When a node publishes, add `weight * change` to each
reader, where `change` is measured from its previous *published* value. No node ever adds up all its links
again. That matters for an index with tens of thousands of members, where each tick changes only one.

**Two numbers per node.** The value and the published value are different things. A node that stays quiet keeps
its new value, so several small moves can add up until they pass the threshold.

**Cost.** Setting up is linear in nodes and links. After that an update costs the links that a published value
travels along, times a logarithm for the queue. Untouched parts of the network cost nothing.

**Traps**

- An ordinary first-in, first-out queue lets a node decide while one of its sources is still waiting. It then publishes
  a value that was never true, and because of the thresholds the damage can stay after the update.
- Following each path separately doubles the work every time paths split and join.
- Assuming that node numbers follow the direction of the links.
- Resetting a value that did not pass its threshold, which lets slow drift go unnoticed.

**Worth saying out loud.** "Thresholds trade accuracy for quiet, and errors build up along a chain: each node can be off by
almost its threshold, multiplied by the weights after it. With decimals, I would also recalculate each node in full
now and then, because adding changes for a whole day accumulates rounding error. With whole numbers there is none."
