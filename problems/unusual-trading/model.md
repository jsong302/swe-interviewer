## The bug

`highs` does not hold every trade. When a new trade is at least as high as earlier ones, those are thrown away. That is safe as long as trades leave only by getting old: the newer trade stays longer, so the earlier ones can never be the highest again.

`cancel` breaks that reasoning. A newer trade can now leave **before** the older ones it pushed out. They are still in the window and should count again, but nobody remembers them. So the highest price is too low, or the lowest too high, and the range too small. So alerts are missing and never false, until the forgotten trades are old.

## The fix

After taking out the trade, build `highs` and `lows` again from the trades still in the window. `onTrade` and the questions stay constant time on average, because each trade is added once and removed at most once. A `cancel` costs time in proportion to the window, here 40,000 steps, which is fine for a few a minute.

With thousands of cancels a minute, keep all prices in a sorted map from price to number of trades (`TreeMap`, `std::map`). Every change then costs O(log n), and nothing is ever thrown away too early.

## Traps

- Building the lists again only if the cancelled trade is the highest or lowest right now. A trade in the middle of `highs` also pushed others out, and they are missing later, when the trades before it are old.
- Putting back only the trade just before the cancelled one.
- Repairing `highs` and not `lows`.
- Searching the whole window for each answer, which is far too slow after every trade.

A strong candidate says: "We drop a trade because a newer one is better and stays longer. Which method makes the second half untrue?"

## The change

- **Today is part of its own average.** The row is saved first and the query includes `day`. With 20 days of 100 shares, 600 shares should raise an alert. But the average is now about 124, and five times that is 619.
- **Days without a row are not counted as 0.** The code divides by the rows it finds. 400 shares on 5 of 20 days is an average of 100, not 400.
- **16 seconds of database calls.** 8,000 shares, two calls each, 1 ms per call. The limit is 2 seconds.
- **The database is now needed for every alert.** One `StoreDown` in the first line, and there is no decision, and no row for later averages.

The averages are fixed for the day, so load them with one query before trading starts. If that fails, use the fixed limit and keep trying. New rows go to another thread, which saves them in groups and keeps them until that works.

Work out one example by hand. Both wrong averages show at once, and both hide alerts without any error in the log.
