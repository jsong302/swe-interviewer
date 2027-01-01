# Model answer

**What is wrong.** Division of whole numbers in C++ drops the fraction, so it rounds *towards zero*. For prices from 0 up, that is the same as rounding down. Below zero it rounds up. With a width of 5, every price from -4 to 4 gives level 0, so this level collects the volume of almost two levels. The other levels below zero are wrong too, except for exact multiples of the width.

The remainder follows from the same rule. C++ promises that `(a / b) * b + a % b` equals `a`. So the remainder takes the sign of the price: `-7 % 5` is `-2`, and not 3.

**The repair.** Divide as before, and look at the remainder. If it is below zero, the price lies inside a level whose bottom is further down: subtract 1 from the level, and add the width to the remainder. If it is zero or more, both numbers are right already. For -7 and a width of 5, `-1` and `-2` become `-2` and `3`. And -2 × 5 + 3 is -7 again.

**Mistakes to avoid.**

- Subtracting 1 for every price below zero. Then -5 lands in level -2.
- Repairing only the level, or only the distance. They must fit together.
- Taking the absolute value of the remainder. For -7 that gives 2, which is the distance to the next level up.
- `std::floor` on a `double` is correct for this range, but not for every 64-bit price. Beyond 2^53, the usual `double` cannot hold every whole number, and rounding can change the level.
- An unsigned width. An `int` price is then converted to unsigned as well, and a small negative price becomes a huge positive one. Here the braces in `return` would even refuse to compile.

**In production.** The fault stays hidden while only shares are traded. It appears with spreads, with products such as power whose prices can fall below zero, and with times before a reference time. Languages differ: in Python, `//` rounds down. So research in Python and trading in C++ can disagree for exactly these prices.
