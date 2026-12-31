# Model answer

**The idea.** Turn the question round. Do not ask which of all the rules cover this symbol. Ask which patterns could cover
it at all. There are only a few: the symbol itself, and each of its beginnings with a star, from the whole symbol down to the star
alone. Look them up in a hash table, from the most specific to the least. The first pattern with a live rule gives the answer.

**Several rules with one pattern.** Keep the ids of the rules for each pattern in the order they were added. The last live one counts.
When a rule is removed, only take it out of the table of live rules, which maps an id to its desk. Its id may stay in the middle of a
pattern's list. When a question finds an id at the end of the list that is no longer live, it drops it and
looks at the one before.

**Why this is right.** An id that is not live can never become live again, because ids are not used twice. So dropping it loses
nothing. And ids leave only at the end, so the order of the others never changes.

**Cost.** Adding and removing are each a fixed number of table steps. A question looks up at most 22 patterns, because a symbol has at
most 20 characters. Each id is dropped at most once, so that work is paid for by the line that added it. The number of
rules does not matter. Memory grows with the number of rules added.

An alternative is a tree with one level for each character. It reads a symbol once from the left and remembers the last
rule it saw. That suits long symbols. For 20 characters, both are fast, and the table is shorter to write.

**Traps**

- Keeping one desk for each pattern. When a newer rule ends, the older one must come back.
- Comparing only lengths. `ACME` and `ACME*` have the same letters, and the exact one wins, also when it is older.
- Forgetting that `ACME*` covers `ACME`, or that a star alone covers everything.
- Stopping at a pattern whose rules have all ended, instead of going on to the next shorter one.
- Searching a long list to remove one id, or stepping over the same ended ids for each question. Many rules may share a pattern.

**Worth saying out loud.** "I assume that the lines are valid, so I do not check for unknown ids. If questions were far
more frequent than changes, I could remember the answer for each symbol, but one new short rule can change
very many of them. In production, I would also return the id of the rule, because the first question after a wrong
desk is always which rule sent it there."
