# Model answer

**The idea.** Keep one position in the text and never copy what is left of it. Find the next start. Check the message
there in the order that makes each step safe: the length field is one to four digits, `10=` and three digits stand exactly where
the length says, and the sum is right. If all of that holds, read the body and go on after the message. If anything
fails, go on one character later.

**Why one character, and not the whole length.** When a check fails, you do not know which part is damaged. It may
be the length itself. Trusting it could jump over the next good message.

**Reading the group.** An entry has no end mark. It ends where the next `269` starts, or at a field that cannot belong to an entry,
or at the end of the body. So `269` opens a new entry with nothing known, and `270` and `271` fill in the entry that is open.
A size that is missing then stays missing, and is not taken from the entry before.

**Cost.** Each valid message is read a fixed number of times, so normal traffic takes time in line with the length of the text.
At a damaged start, about 10,000 characters are added up at most, because four digits cannot claim more. Nearly always it is none, because the place for `10=` is
looked at first. A search for the end of the length field stops at the next `|`, so such searches do not add up to more than one more pass. Apart from the answer, only one message is held at a time.

**Traps**

- Cutting the front off the text after each message. Each cut copies everything that is left, so the time grows with
  the square of the length. In C++, a `string_view` moves along without a copy.
- Turning the length into a number before looking at it. Letters or twenty digits then stop the program.
- Reading past the end when the last message is not complete.
- Splitting a field at every `=`. Only the first one separates tag and value.
- Looking only for the next `10=`, without comparing the length. The length and the sum find different faults.
- Forgetting the leading zeros of the checksum.

**Worth saying out loud.** "This checksum finds a change in any single character that it covers, because two different printable characters never differ by a
multiple of 256. It does not notice two characters that changed places, so it is no protection against somebody who wants to do harm.
On a real connection the text arrives in pieces. A message that is not complete yet would then not be an error. I would wait
for more, with a largest length, so that a damaged length cannot make me wait for ever. I would also count what I
skipped, because skipped text means lost messages."
