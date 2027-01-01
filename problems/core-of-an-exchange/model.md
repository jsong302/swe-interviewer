## Questions worth asking

Which failures must we survive, and what may be lost with the whole building? What does "came first" mean? How fast is a reply? Does any message touch several instruments? Only "cancel everything" does.

## Numbers

- At the peak, one thread is busy for 200,000 × 2 µs in each second: 40%. So one thread can match everything.
- A reply takes 5 + 15 + 30 + 15 + 5 = 70 µs when a second machine must confirm first.
- A forced disk write makes it 150 µs, which misses the target.
- Repeating a whole day takes 468 s. A pause may last 2 s.

## Design

**One numbered list of inputs.** Three machines, one in each room, keep the same list with an existing agreement protocol such as Raft. A follower confirms an entry only when it holds everything before it. An entry from the current leader is safe, with everything before it, when two of three hold it. A new leader needs two of three votes. Each machine votes once in a term (a numbered period of leadership). It refuses a candidate whose last entry has an older term than its own, or the same term and a shorter list.

We differ from standard Raft in one point. Raft forces entries to disk before it confirms them. We confirm from memory, because of the 100 µs. That needs a rule, below.

Gateways check a message and pass it on. The leader gives it a number and a time, sends it to the others and matches it at once, but releases results only when the input is safe. It does not wait to start the next.

"Came first" means the number given by the leader. All members get equal gateways and cables. Two messages a few microseconds apart can still change places on the way. The list is the proof. An order that only gets smaller keeps its number. Any other change takes the number of the change.

**The same program on all three.** The state depends only on the list, so the program never reads its own clock, never uses chance and never asks another system. Before it matches an input with time T, it removes all orders that end at T or earlier. Time in the list never goes back. A lost connection is an entry too.

**Results that can be recognised.** A trade is named by its input number and a count, because one order can cause several trades. Each member connection, the public prices and the clearing house get their own stream, numbered without gaps. All machines produce the same streams, but only the leader sends them. A receiver ignores repeats and asks for what is missing.

**Public prices.** Two publishers send the same messages on two lines, one send for all: 64 Mb/s each, not 12.8 Gb/s. A receiver that sees a gap looks at the other line, then asks a replay server. A full picture with its number is sent regularly.

## What breaks

- **The leader dies.** The others notice within 0.3 s and elect a new one. It has the input of every released result.
- **An order was in flight.** The gateway sends unanswered messages again, with the member's own message number. For each member connection, which keeps its name after a reconnect, the core accepts only the next number. It answers an old one with the old reply and asks for a missing one.
- **The old leader was only slow.** The others are in a newer term and refuse its entries, so it releases nothing new. Anything it repeats has a known number.
- **A machine returns after a crash.** Entries go to disk in the background, so it may have forgotten some that it confirmed. It may neither vote nor confirm until the other two have agreed on a new entry and it has copied everything up to there. If those two cannot agree, because one is unreachable or has forgotten too, trading stays stopped. If two lists are lost, people rebuild from disks and the second building. Terms and votes are always forced to disk.
- **One message crashes the program.** It crashes every copy that matches it. Nothing caused by it was released. The list is kept by a separate process, so earlier entries survive. Staff tell every copy to refuse this message, named by member connection, message number and contents. A list position is not enough: an entry that was not safe can lose it to another.
- **All programs must restart.** A fourth machine, without a vote, saves the state every ten minutes. Repeating the rest of the list takes about 12 s at the average rate.
- **The building is lost.** The second building gets the list a moment later and confirms it. If an entry is unconfirmed for half a second, trading stops, for example when both links fail. So only trades from the last second of trading can be missing there. Before reopening, we compare our list with the trades that the members and the clearing house send us. We cancel those we do not have, with both members and at the clearing house. A new series of numbers starts, so none is used twice.

## Alternatives rejected

- **Disk instead of a second machine.** A database commit or a file is slower, and the record is stuck on the dead machine. Memory in two rooms can lose data only if both machines fail almost together.
- **Wait for the second building.** About 1,000 µs more for every reply.
- **Split by instrument now.** At twice the volume one thread is 80% busy. Before that I would make two to four groups, each with its own list. Then "cancel everything" becomes one entry in each group, and the member gets "done" when all have answered.

The honest limit: if 1,000 messages arrive at one instant, the last waits about 2 ms.
