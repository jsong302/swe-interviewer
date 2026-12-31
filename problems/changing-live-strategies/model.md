## Questions worth asking

What did last month's mistake look like, second by second? Which changes are urgent? What does "stop" do to open orders and positions? What may be broken when someone presses the button? The volume is tiny: 100 changes a day, 8 MB if every process reloads. The hard part is being safe when things are broken.

## Numbers

- $600,000 in two minutes is $5,000 a second across 120 processes. On one process for five minutes the same mistake costs $12,500.
- A stop has to reach 6 gateways, not 400 processes.
- Slowest stop with two repeats lost: 40 ms + 40 ms + 2 × 200 ms = 480 ms.
- Cancelling 12,000 orders takes 2 seconds, so the one-second promise covers new orders only. Say this aloud.

## Design: changes

**Versions.** Every change is a new numbered version that is never edited. It records who, why and what differs.

**Checks first.** Types, allowed ranges, and a comparison with the running value. A size ten times larger needs a second person. This alone would have caught last month's mistake.

**Steps.** One process for five minutes, 12 for another five, then all 120. Processes report their version and their numbers each second. The rollout halts and returns to the old version if orders, refusals or losses move outside bounds or away from the processes still on the old version. Halting is automatic, because a bad change at the second step still costs $500 a second.

**Urgent changes.** Cutting size skips the steps, not the checks, and reaches everything in seconds. The system decides what counts: only listed fields, only in the listed direction. Smaller size qualifies. "Fewer instruments" does not, because it might leave a position unattended. For a pair, both halves are cut together.

**Pairs.** The unit is one group of instruments in both halves. Both processes load the new version and confirm it, then switch at an agreed time. If either fails to confirm, neither switches. If one crashes later, the other pauses.

**Independent limits.** Gateways enforce a maximum order size, rate and position for each strategy. The risk team owns these, in a separate file. Steps cannot catch a mistake that shows only in a busy market; these limits contain it.

## Design: stopping

**At the gateway.** A strategy that loops or hangs cannot obey, so its orders are refused at the door and its open orders are cancelled. Cancels and orders that only reduce a position can still be allowed for a person closing out.

**Its own small path.** Three stop nodes, one per data centre, share nothing with the settings service. The button sends to all three. Each sends its full list of stops to all six gateways at once, and again every 200 ms. The list is repeated, so a lost message repairs itself. Gateways confirm, and the screen shows "5 of 6 confirmed" and names the missing one.

**Easy to stop, hard to start.** One node is enough to record a stop, and a gateway obeys the combined lists of all nodes. Starting again names the stop it ends, and needs two of the three nodes and a second person. A node that missed the news cannot restart trading. If it repeats an old stop, gateways ignore it, because they know that stop was ended.

**Pairs.** The normal button stops both halves, which leaves the positions balanced.

## What breaks

- **A data centre is cut off.** Its node tells its gateways that it has lost the other two. After 10 seconds they refuse orders that add risk. Ordinary breaks last 8 seconds at most, so false stops are rare. In the 20-minute break this would cost about $22,000. Running unreachable at last month's rate could cost $6 million. The ten seconds put up to $50,000 at risk, which I accept.
- **A gateway restarts.** It refuses everything until it has the current stops from a node that can see another node.
- **The settings service is down.** Strategies continue with what they have. A restarted process uses its saved copy only if that version was fully approved and not withdrawn when last seen; otherwise it waits.
- **The button was never tried.** Stop a small strategy for real every week and time it.

## Alternatives rejected

- **One system for both.** Less to build, but a stop is needed most when a change has just broken something.
- **Agreement before stopping.** It prevents false stops, but the button fails when two nodes are unreachable. A false stop costs far less.
- **Ask strategies to stop.** Useful as a polite first message, not as the guarantee.
- **Stop at the first missed message.** Weekly network breaks would become weekly stops.
