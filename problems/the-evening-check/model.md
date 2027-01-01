## Questions worth asking

What went wrong last year? When does each side's day end? How do we recognise the same trade? Who may change our books? How many people handle the results, and by when?

## Numbers

- Both sides are 6 million lines: 30 s on one machine.
- Six people can handle 72 cases before 08:00. A plain comparison leaves 6,000 trades. Comparing by the broker's day leaves 300, from about 50 causes. Show causes, not lines.
- One cent on each trade is $30,000 a day. "Small" needs a limit on the total too.

## Design

**Know what should arrive.** A dated list says which firm sends which files, for which accounts, by when. Last year's mistake was an account that was not in the file, so the check runs in both directions. Every account on our list must have its summary line in the file. If not, it is "not checked", never "agrees".

**Keep, then translate.** Each file is stored untouched, with its arrival time and a version. A small reader for each layout turns it into one common form. Lines in must equal lines out plus lines refused. An unknown instrument code becomes a case.

**Compare when a file arrives.** For each firm, take everything in our books up to the end of *that firm's* day. Use named time zones: London and New York change their clocks on different dates. Each run records the file version, the moment at which we read our books and the version of the rules. So any evening can be repeated. Each run also gets a rising number for that firm and day when it is requested, after a new file or a change in our books. Its results and case changes are published in one step, and only if no newer run has been requested. Older runs are kept for the auditors.

**Match from strict to loose.**

1. By trade number, where there is one. Then compare account, instrument, side, quantity and price. A number that appears twice is a difference too.
2. Otherwise by account, instrument and side. Pair equal lines first. The rest should be joined lines, so compare total quantity and value.
3. If the totals agree, check that our trades can be divided into the broker's lines. If they cannot, that is a difference. If a group is too large to decide, record "only totals agree".
4. If the totals differ, show one difference, such as "100 shares missing in this group". If two identical trades face one line, say "one of these two".

Fees are compared on their own.

The allowed difference comes from its cause. An average rounded to four decimals can be wrong by $0.00005 a share, so $0.50 on 10,000 shares. Fees may differ by a cent for each of our trades in the group. We add up what we let through for each broker, with its sign, and open a case if the sum passes a small daily limit or leans the same way for days.

**Positions and cash are checked separately.** Payments are compared and counted by firm, account, direction, amount, currency and date, and positions by firm, account and instrument. A position difference that equals a known missing trade joins that case. So does the cash two days later. What remains unexplained is a new case.

**Cases.** One cause, one case: a missing account, an unknown code, a missing trade. Each has an owner, an age and the money at risk. An unknown $2 million position can move $40,000 every day. It normally comes before a missing $40,000 payment, which stays $40,000. A payment with a deadline this morning goes first. Age raises the priority.

**Correcting.** The check never changes the books itself. It proposes an entry, one person submits it and a second approves it. The reference is the case number and a counter, so a repeat is refused but a second correction is possible. If the broker is wrong, the case waits for its new file. A case closes when a new run, with the corrected books or file, agrees, or when an allowed person accepts the difference with a reason. "Timing" does not close a case. It names the missing item and the file that must bring it. The item is carried into the comparison of that file, so it shows up again if it is not there. If the file is late, the case is raised.

Fee corrections within the limits are prepared as one list for each broker, so two people can submit and approve them in a minute. Two thirds of real mistakes are the other side's, so copying their numbers would often damage good books.

## What breaks

- **A file is missing.** At 06:00 the screen says "24 of 25 checked" and names the positions nobody has confirmed. The desks know before 08:00.
- **A file makes no sense.** If far fewer lines match than usual, hold the result and open one case for the file.
- **A corrected file arrives.** The run is repeated for that day. Each case has its own number and keeps its work and comments. A difference belongs to an old case only if it has the same trade number, or the same group and side. If its amounts changed, somebody must look again. If we had changed our books and the broker then changed its file too, the new run shows the opposite difference and the case opens again.
- **The program stops halfway.** Start it again. Inputs are stored, and only complete runs are published.

## Alternatives rejected

- **Compare positions only.** Wrong prices do not show, and two mistakes can cancel out.
- **One percentage as tolerance.** On $2 million, even 0.1% hides $2,000.
- **Looser matching with a score.** A wrong match hides two mistakes. Use it only for suggestions.

Storage is modest: the trade lines take 3.2 TB in seven years. Corrected files and results add to it.
