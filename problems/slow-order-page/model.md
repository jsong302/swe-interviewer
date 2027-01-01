# Model answer

## Short answer

I would look before adding anything. That often takes only minutes: run the real query, with the values of a slow client, and see what the database does and where the time goes. If it reads millions of rows to return fifty, the index is probably right, and I would help to add it today. If the time is lost in waiting for another job, or outside the database, it will probably not help.

## Why

**The query is the same, the world is not.** The table may have grown. The statistics that the database plans with may be out of date, so that it chose another plan. One client may have become huge. Another job may hold locks or keep the disk busy.

**Look at the plan.** In PostgreSQL, `EXPLAIN (ANALYZE, BUFFERS)` shows the steps, the expected and the real number of rows, and the time. It really runs the statement, so take care with anything that writes. A large gap between expected and real rows points to the statistics. If it is fast by hand, suspect different values, waiting, or the program around it.

**What an index costs.** Most writes now have more to do. In PostgreSQL, an update that changes no indexed column can often leave the indexes alone. An index on a column that changes often takes that away. An ordinary `CREATE INDEX` blocks writes while it runs. With `CONCURRENTLY` it does not, but it takes longer, and a failure can leave an invalid index that still slows down writes. Drop it or rebuild it.

**Which index.** For one client's last week, client first and time second fits. The entries then lie side by side. The other way round, the database may have to pass many entries of other clients. The plan shows it.

## The case against looking first

Users are suffering, and an index is easy to drop. If the table is small and quiet, trying it is reasonable. That is judgement. Write down the plan before and after, or nobody learns anything.

## An example

A page gets slow every Monday. A clean-up job deletes old rows on Sunday night, and the statistics no longer match. Refreshing them cures it in seconds. A new index would have hidden the cause.

## Sounds right, but false

- "Reading the whole table is always a fault." For a small table, or when most rows are needed, it is often the faster way.
- "An index costs only disk space." Inserts pay for it too.
