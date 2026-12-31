# Model answer

**One rule explains the first three lines.** Before an operator works on two whole numbers, C++ brings them to one type. Types smaller than `int` first become `int`. If one side is then a 32-bit unsigned type and the other an `int`, the `int` is converted to unsigned.

**`1 1 1`, signed 32 bits.** Everything stays signed. 30 - 50 is -20, `left` is -20, and -20 is less than 30.

**`0 0 0`, unsigned 32 bits.** 30 - 50 wraps round to 2^32 - 20, a little under 4.3 billion. An unsigned value is never below zero, so the first two are false. In the last comparison, the position -20 is converted and becomes the same huge number, which is not less than 30.

**`1 0 1`, unsigned 8 bits.** Both sizes become `int` first, so the subtraction gives -20: true. Storing it in `left` keeps the last 8 bits, 256 - 20 = 236: false. In the comparison with the position, `wanted` becomes an `int`, so it works as in school: true.

**`400 144`.** `lots + lots` is an `int`, 400. Stored in 8 bits it becomes 400 - 256 = 144. Adding 0 makes it an `int` again, so it prints as a number.

**`-2 -3`.** Division drops the fraction towards zero, so -23 / 10 is -2. The remainder makes the sum right again: -2 * 10 - 3 = -23.

**In production.** The second line is the expensive one. If more was filled than wanted, "what is left" becomes about 4 billion, and a check such as `left > 0` lets the next order through. A short position compared with an unsigned limit looks enormous.

**How to avoid it.** Use a signed 64-bit type for sizes, positions and money. Where a signed and an unsigned value must meet, C++20 has `std::cmp_less` in `<utility>`, which compares the real values. Turn on `-Wall -Wextra -Wconversion`: `-Wsign-compare` reports the comparison, and `-Wconversion` reports values that may change when they are stored. Neither of them can warn about an unsigned subtraction that wraps round.
