# Model answer

**The idea.** Goods fall into groups: two goods can be compared exactly when a chain of statements joins them. Give
each group a yardstick, for example its first good, and store for every good how it compares with that
yardstick. A question then needs two stored rates and one multiplication, however long the chain was. If the goods
are in different groups, there is no answer.

**A new statement** is one of two things. If both goods are in one group, their rate is already fixed, so compare it
with the statement and change nothing. If they are in different groups, the groups become one. The goods of one group
need rates to the other group's yardstick. The way there is: old yardstick, `b`, `a`, new yardstick.

**Why it is quick.** Always move the smaller group. A good that moves ends up in a group at least twice as large, so it
moves at most about `log2(n)` times. That is `n log n` moves for `n` goods in total. A question takes two lookups in a hash
map and one greatest common divisor of 64-bit numbers. Memory is in line with the number of goods.

**The other good answer** is a union-find with a rate on every link. Each good points to a parent, and following the
parents multiplies the rates. It needs
more care: the parent and the rate must change together, and a recursive search can become too deep
when small groups are not always hung under large ones.

**Exact numbers.** A rate is a pair of whole numbers in lowest terms. The promise about answers holds for every
two goods in one group, so also for a good and its yardstick. One product of two such numbers is at most 10^18 and
fits in 64 bits. Three do not. So bring each result to lowest terms before the next multiplication. Because both
sides are in lowest terms, checking a statement is a plain comparison of two pairs.

**Traps**

- Decimals. A tolerance accepts a false statement that is wrong by one part in a billion. Without a
  tolerance, a true statement may be refused. Dividing two exact numbers at the end brings the same fault back.
- One whole-number value for each good. All answers can be small while the smallest such values do not fit in 64 bits.
- Searching through the statements for each question. It is correct, and far too slow on a long chain.
- Turning a rate the wrong way round when groups join. Name the direction in the code: `x` of this are worth `y` of that.
- A good that nobody has mentioned. It must not be added by asking about it.

**Worth saying out loud.** "A contradiction can only appear inside one group, so joining groups never needs a check.
If statements could be withdrawn, this structure would not be enough, because it forgets which statements
joined a group."
