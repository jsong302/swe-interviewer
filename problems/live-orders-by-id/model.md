# Model answer

**Storing and finding.** The map holds an array. In OpenJDK its length is a power of two. The map takes the key's `hashCode`, mixes the upper half into the lower half, and uses the lowest bits as the position. A lookup goes to the same position and compares keys there, first by hash and then with `equals`. With good hash codes this takes constant time on average.

**Growing.** By default the array has 16 places, and it doubles when the map is more than three quarters full. One unlucky `put` then moves every entry. With a million orders that can take many milliseconds. OpenJDK never shrinks the array when entries are removed, so a loop over a map that is nearly empty stays slow.

So give the size at the start. `new HashMap<>(n)` asks for room in the array, not for a number of orders: ask for about a third more. From Java 19, `HashMap.newHashMap(n)` does that sum.

**Many keys in one place.** They form a linked list. OpenJDK turns a list of more than eight entries into a balanced tree. (If the array has fewer than 64 places, it doubles the array instead.) A lookup there takes about log n steps, if the keys can be compared, as `Long` can.

**A sorted list on the screen.** `TreeMap` keeps its keys in order. One lookup, insertion or removal takes time that grows with log n. `tailMap` gives a view from any id. Finding its first order takes log n steps again, and listing k orders takes k more. If the screen rarely asks, I might keep the hash map and sort a copy.

**A second thread.** `HashMap` allows no change while another thread uses it. Entries can get lost. In `ConcurrentHashMap`, lookups normally do not wait, and writers rarely do. Each call is safe by itself, but two calls are not one step, so use `putIfAbsent` or `compute`. For both wishes together there is `ConcurrentSkipListMap`.

**Worth saying.** "Every key is a `Long` object. For less memory, I would try plain `long` keys."
