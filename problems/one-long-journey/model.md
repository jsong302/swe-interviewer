# Model answer

**The idea.** Think of places as points and of tickets as arrows. We need one walk that uses every arrow once. This is
known as an Eulerian path.

**Where it starts.** A journey leaves each place as often as it enters it, except at its two ends. So count tickets from a
place minus tickets to it. If one place has one more ticket from it, the journey must start there. If all
places are balanced, the journey ends where it began and any place with a ticket will do, so take the first in the
alphabet. Anything else is impossible.

**Finding the walk.** Keep a path. While the last place on it has unused tickets, take the one to the first place in the
alphabet. When a place has none left, move it from the path to the finished list. Then go on from the place
before it, which may still have unused tickets. At the end, the finished list is the journey in reverse. This is
Hierholzer's algorithm.

**Why it is right.** The walk can only get stuck for the first time at the place where the journey has to end, because
every other place that was entered can still be left. So that place really is last. The places finished later are
put in front of it, and so any round trip that was left out on the way falls into its proper position. Taking the earliest place each
time gives the first journey in the alphabet: a choice is put later only when starting with it would leave tickets unused.

**Separate parts.** Balanced places are not enough, because the tickets may form two circles that do not touch. The
finished list is then too short, so comparing its length with the number of tickets catches it.

**Cost.** `n log n` in total for `n` tickets, and memory in line with `n`. In Python, all of the sorting comes first, and the walk
after it is linear. The Java and C++ versions look places up in an ordered map during the walk, and Java also takes each ticket from a
priority queue, so there every step costs a logarithm.

**Traps**

- Starting at the first place in the alphabet when another start is forced.
- Going back and trying again, which can take exponential time, or checking before every ride that the rest is still possible,
  which is quadratic.
- One recursive call for each ride. With 50,000 rides, Python stops at its recursion limit.
- Removing the first element of an array list, which moves all the others. It is quadratic at a busy place. Python and
  Java only move references and may still pass. C++ moves whole strings.

**Worth saying out loud.** "I return the empty list for an impossible pile and for no tickets, as agreed. In real code I would
keep the two cases apart, because one is an error and the other is not."
