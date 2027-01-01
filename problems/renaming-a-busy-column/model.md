# Model answer

## Short answer

Not as it stands. The moment the column is renamed, every old program that asks for `size` fails, and old programs run for another hour. I would either do it in steps that both versions survive, or ask whether the new name is worth it at all.

## Why

**Two versions are running.** A rename has no moment that suits both. So: add `quantity` as a new column that may be null. Release a version that always writes both columns and still reads the old one. When no older version is left, copy the old rows in small batches. Some may have no size at all, so agree what to store for them. Then forbid nulls, read the new column, stop writing the old one, and drop it last. Until the last two steps, going back one version is easy.

**Locks.** In PostgreSQL the rename itself is quick, because only the description of the table changes. But it needs a lock that excludes even readers. If a long query is running, the script waits for it, and later queries queue behind the script. A short `lock_timeout` keeps each such jam short. Then wait a while and try again.

**Forbidding nulls** makes PostgreSQL read the whole table under that same lock. From version 12 it skips this if a valid `CHECK` constraint already proves that there are none. From version 18 you can also add the rule as `NOT VALID` and validate it later while writes go on. Such a constraint can be added as `NOT VALID`, which is quick, and validated later while writes continue. Other databases differ, so read the manual for yours.

## The case against the long way

This is judgement. The steps mean several releases, days of two columns that can disagree, and a clean-up that people forget. If a planned stop is possible, stop, change, start is easier to get right. A view or a mapping in the program can also hide an ugly name at almost no cost.

## An example

A team adds a column with one quick command. A report has been reading the table for 20 minutes. The command waits for the report, every order waits for the command, and the site is down because of a change that takes milliseconds.

## Sounds right, but false

- "Adding a column with a default rewrites the table." In PostgreSQL, since version 11, a plain `integer DEFAULT 0` does not. A default that differs for each row still does.
- "It took one second on the test copy, so it is safe." The copy had no long queries and no old programs.
