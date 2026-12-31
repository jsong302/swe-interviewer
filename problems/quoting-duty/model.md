# Model answer

**The idea.** Whether the maker is quoting can only change when an order or a halt starts or ends. So turn
every row into two changes: add its size at `start`, take it away at `end`. Halts are the same, with a size of
one. Go through the times in order with three running totals: bid size, ask size and halts in progress. After each
time, ask one question: is the maker quoting now? Remember when the current stretch began, and settle it when the
answer turns to no.

**Why joining the periods first does not work.** Merging overlapping orders into longer periods answers
"is any order live?". Here a side counts only when the sizes *add up* to enough, so three small orders may
qualify together and none alone. Running totals handle that with no extra effort.

**All changes at one time together.** When one order ends at the moment its replacement starts, the
total must not be looked at halfway. Grouping changes by time removes the question of which comes first. Checking
after each single change breaks a long stretch into two short ones, and then both may fail `shortest`.

**Cost.** Sorting the times dominates: `n log n` for `n` rows. The walk is a single pass. The number of
milliseconds in a day never matters.

**Traps**

- Overlapping halts need a count, not a yes or no. Otherwise the first halt to end switches the market back on.
- `shortest` applies to a whole stretch, not to each piece between two changes.
- Both comparisons are "at least".
- Nothing special is needed after the last time: every period has ended, so every stretch is already settled.

**Worth saying out loud.** "I assume a row is live from its start up to but not including its end, which is why
touching rows leave no gap. If this had to run live, I would keep the same totals and update them as orders
come and go, but I would have to group changes that carry the same timestamp, or accept a stretch that looks
broken for zero milliseconds."
