## Short answer

First I check that the full logging is off, close access to those logs, and tell the security team. Then I make the tokens useless: withdraw them and issue new ones, in an order that does not stop clients from trading. Only after noting what was exposed and who looked at it do I have the lines removed, copies included. Names and account numbers cannot easily be replaced, so for them the question is who saw them and whom we must inform.

## What is fact

- A secret that others could read has to be treated as known to them. Deleting a copy does not change what was read.
- Some tokens are signed and accepted without asking a central list. They may keep working until they expire, if they expire at all. I would find out how this service can refuse them earlier: a list of withdrawn tokens, a check of the login session, or a new signing key, with the old one refused everywhere. That last step also logs out everybody else.
- Under the European data protection law (GDPR), the company responsible for the data must report a breach to the authority without undue delay and, where feasible, within 72 hours of becoming aware. A breach unlikely to put people at risk is exempt. Specialists should judge that, so they are called early.

## What is judgement

How hard to react depends on what the tokens allow. If they can place orders, I would act within minutes and accept some disturbance. If they only read public prices, I might wait for the evening.

## Afterwards

Log a fixed list of harmless fields, instead of removing known bad ones from everything. Let full logging switch itself off, and send it to a separate place with few readers. Search the logs every day for patterns that look like tokens.

## The case against

Lean logs make the next fault slower to find, and that costs money too. So developers need a proper way to see full requests: for one client, for a short time, with a record of who asked.

## An example

To follow one client through the logs, write an internal number instead of the name. A plain hash of an eight-digit account number is not enough. Somebody can try all 100 million of them.

## What sounds right and is false

- "It is internal, so it is not a leak." If the tokens are still valid and nothing else is asked for, whoever reads one may be able to act as that client.
- "We deleted it, so it is dealt with." Copies may remain, and deleting lines does not withdraw a token.
