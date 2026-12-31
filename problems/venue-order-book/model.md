# Model answer

**The idea.** Keep three things: each live order by id, the ids each firm has live, and for each side the total size at every price. A cancel looks the order up, so it knows which price to reduce. The total at the best price is then a lookup, never a sum over orders.

**Finding the best price.** Adding is easy, because a new price either beats the best or does not. Removing is the hard half: when the best price empties, something must know the next one. In Java a `TreeMap` from price to size answers directly. Python has no sorted map in its standard library, so the reference uses a heap and leaves empty prices in it. `best` throws them away only when they reach the top. Each price is pushed once and thrown away once, so the cost spreads out to O(log n) per change.

**Leaving a firm out.** With one shared structure, you would have to step over every price where the firm is alone, and a heap cannot be read past its top without taking it apart. Keep the same structure per firm as well. The answer is the best of at most 39 firm bests, and the size is everybody's total at that price minus the firm's own. Each add or cancel now does the same work twice, which is a fair price for a bounded query.

**Traps**

- Remembering the best price and forgetting to refresh it on one path, usually `cancelFirm`. Send every removal through one method.
- Leaving cancelled ids in the firm's list. The count is then too high, and an order may be removed twice.
- Skipping a price because the firm has an order there. Somebody else may be there too.
- In the heap version, a price that empties and fills again must not be pushed a second time, or a busy price grows the heap all day.
- In Java, `PriorityQueue.remove(x)` scans the whole queue.

**Cost.** Add and cancel are O(log p) for p prices. `best` is O(1) with a sorted map (O(log p) to reach the end of the tree) and O(1) most of the time with the heap. `cancelFirm` costs only what that firm had. `bestWithout` is O(firms). Memory follows live orders, plus empty prices not yet cleared in the heap version.

**Out loud.** A strong candidate says early that removal is what decides the design, gives the cost of each call before coding, and separates the worst single call from the average one. A heap can clear thousands of empty prices in one `best` call after a big firm leaves, and a trader would notice that pause. They also say what they would do with very many firms: keep the firms themselves ordered by best price, so the best two are enough.
