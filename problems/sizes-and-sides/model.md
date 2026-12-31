# Model answer

**Line 1: `65536 4295032832`.** The product of two `int` values is an `int`, whatever it is stored in. 65,536 is 2 to the power of 16, so the true result is 2 to the power of 32, plus 65,536. An `int` keeps only the lowest 32 bits, and 65,536 is left. In the second sum the cast applies to `price` first, so the whole product is a `long`.

**Line 2: `67 C`.** A `char` in arithmetic becomes an `int`, so `side + 1` is 67. The additions go from left to right: a number first, then text. The cast turns the second 67 back into a character.

**Line 3: `12`.** `lots += 2.9` means `lots = (short) (lots + 2.9)`. The hidden cast cuts 12.9 to 12. Written out as `lots = lots + 2.9`, it would not compile.

**Line 4: `-3 -1 1`.** Division rounds towards zero, and the remainder takes the sign of the left side. `Math.floorMod` gives the remainder that belongs to a quotient rounded down, here -4. So with a positive divisor it is never negative.

**Line 5: `[1, 4]`.** The argument `one` is an `int`, so `remove(int)` takes away the entry at position 1, which is 3. The argument `two` is an `Integer`, which fits `remove(Object)` without unboxing, so the value 2 goes.

**In production.** The first fault appears on a busy day, when a price in small units times a large size passes 2,147,483,647. The value may be negative, or it may be small and look right, as here. Then a limit check lets a huge order through. A negative remainder breaks code that picks a queue with `id % n`.

**How to avoid it.** Keep prices, sizes and values as `long`. Use `Math.multiplyExact` where a wrong value is worse than a stop: it throws an `ArithmeticException`. Use `Math.floorMod` for positions. For a list of numbers, write `remove(Integer.valueOf(x))` when you mean the value.
