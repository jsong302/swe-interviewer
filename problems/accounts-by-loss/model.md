# Model answer

**What is wrong.** The code subtracts two values and uses the sign of the result. This only works if the difference fits the type.

- `a.profit() - b.profit()` is an `int`. For 2,000,000,000 and -2,000,000,000 the true difference is 4,000,000,000. It does not fit, and wraps round to a negative number. So the huge profit counts as smaller than the huge loss.
- The difference of the times is a correct `long`, but the cast keeps only its lowest 32 bits. An `int` ends at about 2.1 seconds in nanoseconds. Beyond that the sign can be wrong, and a gap of exactly 2 to the power of 32 becomes 0, which looks like a tie.

The third step is safe as it stands. Account numbers are positive, and the difference of two positive `int` values always fits. A later change that allows negative numbers would break it silently, so it is better to compare there too.

**The repair.** The sort needs to know which value is smaller, not by how much. Use `Integer.compare` and `Long.compare`, or build the order from the fields with `Comparator.comparingInt`, `thenComparingLong` and `thenComparingInt`. The second form reads like the rules in the text and boxes nothing.

**A tempting half repair.** `Long.compare(a.profit() - b.profit(), 0)` still subtracts in `int` and only then widens. Dividing the time to whole seconds loses the order inside one second.

**What the sort may do.** An order that contradicts itself, with A before B, B before C and C before A, breaks the contract of `Comparator`. The sort may then return a wrong order, or throw an `IllegalArgumentException` that says the comparison method violates its contract. Whether it throws depends on the data, so the fault can sleep for months.

**How to test it.** Use pairs and triples of random values that include the smallest and largest `int`. Check that swapping two accounts swaps the sign, and compare the result with a slow, simple version.

**Decimals and gaps.** For `double`, use `Double.compare`, which also gives NaN a place. For missing values, `Comparator.nullsFirst` or `nullsLast` says where they belong.
