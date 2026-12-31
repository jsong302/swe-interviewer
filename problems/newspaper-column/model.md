# Model answer

**The idea.** Split the work in two. First decide which words belong to a line, then set that line. For the first part, keep the total length
of the words in the line. The next word fits if the letters so far, one space for each word already in the line, and the new word are together no
longer than `width`. If it does not fit, set the line and start a new one with this word.

**Setting a line.** The spaces to share are `width` minus the letters. With `g` gaps, each gets the whole part of the division by `g`, and the
remainder says how many gaps get one more. Those are the first ones in odd lines and the last ones in even lines. So a gap is wide if its number is
below the remainder, or, from the other side, if its number is at least `g` minus the remainder.

**The two exceptions.** A line of one word has no gaps, so it must return before the division. The last line is whatever is left after the loop. It is
joined with single spaces, and the same line of code covers a last line of one word and, in Python and Java, an empty text.

**Cost.** Every word is looked at once and copied a fixed number of times. The time and the memory grow with the length of the finished text.

**Building the text.** Adding each line to the text so far may copy that text every time, and then the work grows with the square of its length. In Java, a string
cannot be changed, so `text += line` always copies. In Python, the standard interpreter often avoids the copy, but the language does not
promise it. Collect the pieces instead: a `StringBuilder` in Java, a list and one `join` in Python. In C++, `+=` on a
`std::string` adds at the end and only now and then moves the text to a larger space, while `text = text + line` builds a new string each time. The same mistake can
hide in the input: cutting the used words off the front of a list copies all the others.

**Traps**

- Forgetting the single spaces when checking whether a word fits, or counting one too many, so that an exact fit is refused.
- Putting the whole remainder into one gap.
- Widening the last line when it is the only one.
- Leaving a space at the end of a line, or a newline at the end of the text.
- Counting only widened lines when deciding between left and right. The rule counts every line.

**Worth saying out loud.** "I keep the choice of words apart from the layout of a line, so each can be tested alone. If the text had other
scripts in it, I would ask what a character is, because `length` counts code units in Java and bytes in C++."
