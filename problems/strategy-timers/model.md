# Model answer

**One order for everything.** Each timer gets a due time and a start number, both fixed when it starts. Sorting by that pair gives exactly the order the problem asks for, and it is the same order in every stage.

**Finding a timer in two ways.** A map finds a timer by name. An ordered structure finds the one that is due next. There are two good ways to keep them in step. A balanced tree can remove a cancelled timer at once in O(log n), which is the Java answer. A heap cannot, so the Python answer leaves the dead entry in place and drops it when it reaches the top. The start number tells a dead entry from a new timer with the same name.

**Pausing.** A pause moves all of a strategy's timers by the same amount, so their order among themselves never changes. Give each strategy a private clock that stops while it is paused, and store due times on that clock. A pause or resume then changes one number. A second structure over the strategies holds, for each one that can fire, its next timer in shared time. `advance` looks only at the front of that.

**Cost.** Every start, cancel, pause and resume is O(log n), averaged over calls for the heap version. `advance` is O(log n) per timer fired, and constant when nothing is due.

**Traps.**

- Checking only that the name is running, not which start it was. The replaced timer then fires at its old time.
- Marking a name as cancelled, which also kills the next timer with that name.
- Breaking ties by name, or by the place a map gives a replaced key.
- Letting a second pause overwrite the time of the first.
- Giving a timer started during a pause the shared clock instead of the stopped one.
- Firing strategy by strategy, so that the result is no longer in order across strategies.
- Changing a strategy while it sits in the ordered set of strategies. It must be taken out first and put back afterwards. The C++ reference stores a copy of the key in the ordered map, so a change cannot break the order, but the entry must still be replaced.

**Memory.** With one-hour timeouts cancelled within a millisecond, dead heap entries would pile up for an hour. Rebuilding the heap when more than half of it is dead keeps memory in line with the running timers, at a small average cost.

**What a strong candidate says.** They name the usual case first: "`advance` is called all the time and normally does nothing, so that path must be almost free." At stage 3 they say what stays the same before writing code: "Within one strategy the order cannot change, so I only need to store how far its clock is behind." They also question the feature itself, because an exchange does not stop its clock when we pause ours.
