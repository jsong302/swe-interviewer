# Model answer

**The idea.** What matters is which numbers have arrived, and those come in long runs. Store each run by its first and last number, sorted, with no two runs overlapping or touching. The size then depends on how many holes there are, not on how many messages were sent. Everything else can be read from the runs: the next number needed is one past the first run (or 1), and the missing ranges are the spaces between runs.

**Adding a packet.** Find the runs that overlap the packet or sit directly beside it. They are neighbours in the sorted order. Replace them all with one run from the smallest start to the largest end. The number of new messages is the packet's length minus its overlap with each of those runs. One packet may swallow thousands of runs, but each run is swallowed once, so the average cost stays low.

In Java this is a `TreeMap` from first to last, with `floorEntry` and `lowerEntry` to walk backwards. In Python, two sorted lists and `bisect` do it. Inserting into a list moves the items behind it, which is one fast memory copy.

**Asking for replays.** A number should not be requested if it was received or has already been asked for. That is the same kind of set, so keep a second copy of the same structure holding both. A request takes the lowest hole in it, cuts it to the allowance, adds it back as covered, and repeats. The work depends on the ranges returned, not on the holes skipped. When the replay connection is lost, the second set becomes a copy of the first. That costs one pass, for something that happens a few times a day.

**Traps**

- Runs that touch but do not overlap, such as 1-3 and 4-6. If they stay apart, the next number needed is wrong and `missing` can return a range that ends before it starts.
- A packet that lies entirely inside a run must not shorten it.
- Subtracting only the first overlap when a packet covers several runs.
- Treating every number below the highest as a duplicate. Late is not the same as twice.
- Marking a whole hole as requested after asking for a part of it.
- Forgetting that a requested message can arrive on the ordinary lines first.

**Cost.** For r runs, `receive` is O(log r) on average, plus the copy in the list version. `nextNeeded` is constant with lists, `missing` is O(r), and a `request` is O(log r) for each range returned.

**Out loud.** A strong candidate says that memory follows the holes, not the messages, and asks how bad the holes can get. They compare the tree with the sorted list for real sizes instead of quoting only the growth rate. They also raise what a live system needs: a limit on how long to wait for a replay, and what strategies should do with prices while a hole is open.
