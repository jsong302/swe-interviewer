# Model answer

## Short answer

Not all five without asking. Fees, reports and client messages probably only need to hear about the trade, so the log suits them. The spending limit is different if the next order is checked against it. Being a second behind then means deciding on an old number. I would reserve the amount in the same step that accepts the order. Telling the limit service afterwards leaves a gap. What a client owns is the same kind of case if they may only sell what they have.

## Why

**Calls in turn add up.** The times add, and so do the failures. If each call works 99.9% of the time, and they fail independently, all five work about 99.5% of the time. A fault in client messages should not stop trading.

**A log turns this round.** The trading service writes once. A receiver that was down can go on from the place it last noted. A sixth can join without a change to the trading service, and can read old trades if they are still kept. In Kafka that is seven days by default. If a receiver's place in the log is gone, Kafka by default goes on with new trades only, so decide what should happen.

**What it costs.** A receiver can be behind and nobody notices, so measure the delay and raise an alarm. Trades can arrive twice, so each needs a number and each receiver must ignore a repeat. Kafka keeps the order only within one partition, so trades of one account belong together.

**One gap in both versions.** The service saves the trade and crashes before it tells anybody. Write the trade and a note "to be sent" in one database transaction, and let a separate step send the notes.

## The case against

Five calls in a row are easy to read, and an error shows up where it happens. With two receivers that rarely fail, in one team, a log is more to run than it saves. Calling all five at the same time, with short time limits, may be enough. This is judgement about size and people.

## An example

The report service stops, and nobody looks for ten days. The log keeps seven. Somebody must fetch the missing trades from the database.

## Sounds right, but false

- "With a log, the services are independent." They still share the format of a trade. Changing it needs the same care as changing a call.
- "Exactly-once in Kafka means that the client gets one message." It covers reading and writing within Kafka. An e-mail is outside it.
