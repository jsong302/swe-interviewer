# Model answer

**The idea.** Turn the text into steps, where each operator comes after its operands. `2 + 3 * 4` becomes `2 3 4 * +`. Running the steps needs one stack: a number goes on top, and an operator replaces the top two values with its result.

**Getting the order right.** While reading, keep the operators that still wait in a second stack. A new operator first releases every waiting operator of the same or a higher rank. "The same" is what makes `10 - 4 - 3` go from left to right. An open bracket stops this release, and the closing bracket releases everything back to it. A sign stands where a value should begin, so one flag is enough to recognise it. It has the highest rank and releases nothing when it arrives.

**Names.** `define` reads the text once and keeps the steps. A value is worked out when somebody asks, and then kept. While working it out, record for each name in the text that this value depends on it. When a text changes, drop the kept value of that name, then the values that depend on it, and so on. Stop at a name without a kept value: everything above it has been dropped already.

**Circles.** Before working out a name, store "no value" for it. If the work comes back to the same name, it finds this and the whole circle ends up without a value. That is right, because every name on the way depends on the circle.

**Traps**

- `//` in Python rounds down, so `-7 // 2` is -4. `int(a / b)` goes through a decimal and is wrong for large numbers. Java and C++ drop the fraction.
- `int` in Java or C++ is too small.
- Dropping only the direct users of a changed name.
- Keeping "no value" for a missing name and not dropping it when the name is defined later.
- A shortcut that makes `0 * name` zero when the name has no value.

**Cost.** Reading and running are linear in the length of the text. Each name is worked out at most once after a change that affects it, even if it is used in many places. Each link is made while a value is worked out, and followed at most once, so dropping values is paid for by working them out. `define` also removes the links of the old text, or old links would drop values without need. Memory is linear in the current texts and the number of names seen.

**Out loud.** A strong candidate says that functions calling each other, one for sums, one for products and one for single values, would work equally well for reading. Here, each text is read once, and only a chain of names uses the call stack. A version that reads the next text in the middle of the current one adds up the brackets of all names on the way.
