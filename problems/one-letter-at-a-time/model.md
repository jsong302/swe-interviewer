# Model answer

**The idea.** Think of the words as places, with a road between two words that differ in one letter. A search in layers
finds the fewest steps: first all words one step away, then all words two steps away, and so on. The new part is
the choice between chains of the same length. For that, search from `end` and note for each word how many steps are left. Then walk from
`start`. At each word, look at the neighbours that are exactly one step closer to `end`, and take the alphabetically first one.

**Why the walk is right.** A shortest chain must get one step closer with every word, and every word that is one step closer does lead to `end`.
So each choice is safe, whatever comes later. Alphabetical order of chains is decided at the first difference, so the earliest
possible word must be taken at every place, starting from the front.

**Finding neighbours.** Comparing a word with all others makes the search quadratic: 15,000 words mean up to 225,000,000 comparisons.
Instead, blank out one letter of a word, for each position in turn, and put the word into the group with that pattern. So the neighbours of a word are the other members of its groups. The other good way is to change each position to each of the 26 letters and look
the result up in a hash set. The Java answer does this.

**Cost.** Let `n` be the number of different words, with `start`, and `k` their length. Building the groups makes `n * k` patterns of `k` letters each. A group has at most 26 words,
so the search reads at most `26 * n * k` entries. Trying letters makes at most `25 * n * k` look-ups, each with a new word of `k` letters. So all three answers grow in line with `n`.

**Traps**

- `end` must be in the list. `start` need not be, so it has to be added before searching backwards.
- Trying the letters `a` to `z` at the first position, then at the second, does not give the neighbours in alphabetical order. From `rod`, it finds `sod`
  before `rob`.
- Choosing the alphabetically first word while walking back from `end`. Then the late words in the chain decide, not the early ones.
- Collecting all shortest chains and taking the smallest. Their number can grow exponentially with the length.
- Following the chain with one nested call for each word. In Python, a long chain goes past the limit on nested calls.

**Worth saying out loud.** "Searching from the start can work too, if the neighbours of each word are visited in alphabetical order. Then
every layer is in the order of its best chains, and the first way to reach a word is the best one. But that needs a proof, so I
would write the version that is easier to defend."
