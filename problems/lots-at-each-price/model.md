# Model answer

**What is wrong.** A `BigDecimal` holds a whole number and a scale, which says how far to move the decimal point. For a price read from plain text, the scale is the number of decimals. `101.5` is 1015 with scale 1, and `101.50` is 10150 with scale 2. `equals` compares both parts, so the two are not equal, and their hash codes normally differ too. `compareTo` compares only the value and returns 0. So the hash map makes two entries for one price.

**The repair.** Give every price one form before it is stored and before it is looked up. `stripTrailingZeros` does that. Use one helper method for `add` and `at`.

**The second step.** For 200 the stripped form is 2 with scale -2, and `toString` writes it as `2E+2`. Use `toPlainString` for text that people or other programs read.

**Another way.** A `TreeMap` uses `compareTo` instead of `equals` and `hashCode`. So the same price is found in either form, and the report needs no sort. But the map keeps the key in the form that came first. The report may then show `101.50`, so the text still needs the same care.

**Tempting half repairs.** `setScale(2, ...)` with rounding joins prices that differ in the third decimal. Without a rounding mode, it throws an `ArithmeticException` for them. Cutting zeros off the text turns 200 into 2.

**What about `double`?** Two texts with the same value give the same `double`, so a simple lookup would work. Calculated prices would not: 0.1 + 0.2 is not the same `double` as 0.3. And `new BigDecimal(0.1)` takes over the exact binary value, which is not 0.1. Create it from text.

**In a fast program.** I would convert each price once, where the message is read, into a `long` that counts the smallest price step. Then equal prices are equal numbers, and comparing costs almost nothing.

**In production.** The total over all prices stays right, so a check of the total finds nothing. The best price shows too few lots, and a strategy trades too small.
