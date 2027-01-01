## Short answer

Both claims go too far. A type check can find one class of mistakes even in code that no test runs. Tests check whether the results are right, for the cases we thought of. Here the largest risk is the files themselves, and no compiler sees those. So I would check every row on arrival, turn it into a proper object, and use types from there on. I would choose Python with annotations and a checker in the build, because our team knows it. A team that knows Java would do well with Java.

## What is fact

- A type check sees only what the types express. If price and quantity have the same number type, swapping them passes. With two types that the checker keeps apart, such as two small classes, it can be caught.
- Python itself does not enforce annotations when the program runs. They help readers, editors and some libraries. To find mistakes beforehand, somebody has to run a checker such as mypy. By default it skips the insides of functions without annotations, and it lets almost anything through for a value marked `Any`.
- Java has gaps too: a reference may be `null`, and many casts are checked only when the program runs.
- Plain Python still has types. `"1" + 1` raises an error. It happens when the line runs, not before.

## What is judgement

- The longer a tool lives and the more people change it, the more types are worth. Renaming a field in a large program without them is slow and nervous work.
- For thirty odd file formats, short and flexible code is worth something, and people get results sooner.
- Writing every business rule as a type makes simple changes hard. I would start with the values that are easily confused.

## The case against

For a tool that lives six weeks, annotations may not pay. The compromise can also be the worst of both: annotations that nobody checks can be wrong, and people trust them.

## An example

A broker starts to send prices in pence instead of pounds. The file is valid, the number is a number, and every type is right. The tests use last month's file and pass. A check on arrival, that the price is within 20% of yesterday's, would notice it on the first night.

## What sounds right and is false

- "With full test coverage, types add nothing." Coverage means that lines ran with some values. A type check can also speak about values that no test used.
- "Dynamic languages have no types." The values have them. They are checked later.
