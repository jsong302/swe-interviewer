# Model answer

**The idea.** A phrase of 20 characters can only appear under 20 different starts. So keep one ranking for each start, with all phrases that may be shown under it, best first. `suggest` reads the first four entries of one ranking. A change of one phrase touches at most 20 rankings.

**The order.** An entry holds the total and the phrase. Compare larger totals first, then the phrases in alphabetical order. No two entries are equal under this rule, so every phrase has one exact place, and that place can be found again by searching for it.

**Changing a phrase.** Every change follows the same three steps: take the phrase out of its rankings with the old total, change the facts, and put it back with the new total. The phrase is in the rankings only while its total is above 0 and it is not blocked. Then no method needs special cases.

**Why not only the best four?** While totals only rise, four phrases for each start are enough. A phrase can enter the four only at the moment it is used, so it can be compared with them then. This is a fine answer to stage 2. As soon as a phrase can leave, somebody must know the fifth. Searching all phrases for it is slowest for exactly the popular short starts. One alternative keeps four per start, and finds them again among the phrase that is equal to the start and the four of each start that is one character longer.

**Traps**

- Sorting by total only, so that equal totals come out in the order of arrival.
- Changing the total first. The old entry can then no longer be found, and the phrase shows up twice.
- Forgetting that the phrase itself is one of its own starts.
- Letting a total fall below 0, so that later uses seem to be lost.
- Ignoring uses of a blocked phrase.
- Totals above 4,294,967,295, which fit into no 32-bit number, signed or not.

**Cost.** Let n be the number of phrases and L the longest length. In Java and C++, a change is O(L log n) comparisons, plus O(L²) characters to build the starts. `suggest` reads only four entries. Java first walks down the tree to the best one, which is O(log n). Python has no sorted set in its standard library, so the reference keeps sorted lists. Finding the place is O(log n), but inserting moves the entries behind it. That is O(n) in theory, and only some microseconds for 25,000 entries, because it moves one block of memory. Memory is O(n L) entries, at most 500,000 here.

**Out loud.** A strong candidate asks how often each call happens before choosing. They say which call pays for the speed of the other, and estimate the memory. With very many phrases, they would accept answers that are some seconds old, and store those for the shortest starts close to the users.
