# Model answer

**Understand first.** The market holds numbers, conditions turn them into true, false or unknown, and alerts remember
one bit: armed or not. So a moment that should not exist does lasting harm, and rule 5 is the important one.

**Bug 1, in `desk`.** A fill changes two numbers, and the desk looks at the alerts after each of them. In between, the
shares are in the position and still open. An alert on both fires by mistake. Change both numbers first, then look
once. Swapping the two only moves the fault to other alerts.

**Bug 2, in `group`.** `any` stops at the first unknown part, although a later part may be true. So the order of
the names matters. Unknown counts only without a decisive part. Treating unknown as false is wrong too, because `not`
would make it true.

**Changing a condition.** Other conditions and alerts hold the object, not its name. If a new object takes the name, they
still hold the old one. In C++ that one is even destroyed, so they point at nothing. Either give the object new content,
or hold names and look them up. Rule 3 allows only earlier conditions, so "it exists" is not enough. Alerts keep their
armed bit, and the change is one step that may fire them.

**Speed.** A new price touches few conditions. Three costs must go.

- Which limits did the price pass? Keep the limits of each number sorted and take those between the old and
  the new price. Be exact at the ends: above 100 changes between 100 and 101, below 100 between 99 and 100.
- What depends on them? Remember the value of each condition and who uses it, and carry on only where a value changed.
- A group with thousands of parts cannot ask them all. Count the parts that are true, false and unknown. A part that is
  named twice counts twice.

Rule 3 gives a good order for carrying on: always take the condition that was added first. All its parts are then final,
so each condition is worked out once. In another order the same condition may change several times in one step.

An alert must see final values only. If it is told on the way, it can see a state that never existed. Alerts that fire
together are recorded in the order in which they were added. Looking only when somebody asks is wrong too: a price
that came and went must leave its mark.

A new price then costs a search, the values that change with their links, and some sorting. Losing a price touches every
condition on it. Adding or changing a group still costs all its parts.

**Said out loud.** "I shared `group` and rule 2, and asked for cases where the order of the names matters." "You replaced
the entry in the map. Who still holds the old object?" "Let me run both versions on random days."
