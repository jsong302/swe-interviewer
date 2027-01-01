# Model answer

## Short answer

To the product manager: "While the sites cannot talk, neither knows what the other has accepted. So for those minutes we may have to refuse some orders that would have been fine, or accept some that break the limit. Which hurts more is a business decision, and we should take it today, not during the fault."

My proposal: give each site a part of the limit in advance, say $500,000. Each decides alone up to its part, and refuses above it. The limit holds, and clients far below it notice nothing.

## Why

**This cannot be engineered away.** A site can say yes alone only within a part that was set aside for it. When that is used up, it cannot know whether the other site has room left. With a second to answer, it must refuse or take a risk. Better hardware makes breaks rarer, not impossible.

**The choice belongs to the feature.** For a limit on spending, I would refuse. For a list of past orders, I show what I have and say how old it is.

**Slow looks like broken.** A site sees only silence. So it needs a time after which it acts as if alone. Too short, and it acts on every hiccup. Too long, and orders hang. With fixed parts, most orders do not depend on it.

**Afterwards.** The sites exchange their orders and set the parts anew. Orders need unique numbers, so that none is counted twice.

## The case against

With fixed parts, a client who uses only one site is refused at $500,000 while the other half lies idle. Parts can move while the link works, which is more to build. If an overrun is cheap, each site could allow the full $1 million by itself and correct later: $2 million at worst. Or one site leads, and the other refuses orders when it is cut off. Then half the system stops. The choice between these is judgement.

## An example

A theatre sells tickets at two desks. When the phone line between them fails, each desk sells only its own half of the hall. Somebody is sent away while the other desk has free seats. But no seat is sold twice.

## Sounds right, but false

- "Of consistency, availability and partition tolerance, pick any two." Breaks happen whether you pick them or not. The choice is what to give up during one.
- "A majority vote solves it." With equal votes, two separated sites have no majority. Give one site more votes, and the other one stops during a break. A third place can help, but a side without a majority still stops.
