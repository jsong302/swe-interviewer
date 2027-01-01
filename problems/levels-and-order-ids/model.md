# Model answer

**Levels.** The best price is read after every message, and changes are close to it.

- **`std::map`.** Normally a balanced tree, where every level is a node with its own allocation. A search follows pointers from node to node, and each step may miss the cache. In return, pointers and iterators stay valid until their own element is erased.
- **Sorted vector.** Store it with the best price at the *end*. A change near the best price then moves only a few elements. A far level moves many, but that is rare. An insertion or an erasure invalidates pointers and iterators from that position on. If the vector has to take a larger block, all of them become invalid. Changing a size in place invalidates nothing.
- **Array with a slot for each price.** A level is found with one subtraction, and nothing moves. It costs memory for every possible price. When the best level empties, you must search for the next one, for example with a bitmap. Prices outside the range need a plan.
- **Hash map.** It has no order, so finding the next best price means looking at all levels.

I would choose the sorted vector, or the array if the range of prices is known and small. A map can be right too, for example if other objects must keep pointers to levels.

**Orders by id: a hash map.** A search takes constant time on average. `std::unordered_map` has two usual costs: each element is a node with its own allocation, and now and then one insertion rehashes everything. With 200,000 orders that may take milliseconds. Call `reserve` before the open.

A rehash invalidates iterators, but not pointers or references to elements. Hash maps from other libraries often keep their elements in one flat array, but a rehash then moves them too.

**Together.** Keep the price in the order, rather than a pointer into a vector that changes. To cancel from the middle of a queue in constant time, link the orders of a level to each other.
