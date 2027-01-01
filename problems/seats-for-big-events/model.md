## Questions worth asking

What may bend when things go wrong, and what may not? What does the payment company promise about repeats and missing answers? Can money be reserved first? Who should get in first? A pause is fine. Selling a seat twice is not.

## Numbers

- One million people in a minute is about 16,700 requests a second. The database manages 5,000.
- 20,000 orders fill the event. At 100 payments a second that takes at least 200 s.
- I give the big sale 80 payment starts a second and keep 20 for other events, so it takes at least 250 s.
- Let 100 people in each second, because about 80 of them will pay. At about five transactions each they use 10% of the database.

## Design

**The waiting page** is a file on the content network. Each person who joins gets a signed pass with their place, tied to the account. Everybody who joins before the opening is in one group, and the place inside the group is calculated from the account id and a secret key. It is a draw: being early gains nothing, and joining again gives the same place. Later arrivals form a new group for each minute.

One small public file says "now serving group 1, up to place X". Every page reads it every 10 seconds: 100,000 requests a second. That would take 50 of our servers, but is easy for the content network. A controller moves X forward. The gate checks the pass and never lets more than 100 people a second through.

**Seats** are rows with a state: free, held until a time, paying, or sold. At the biggest events buyers choose a block and a number of seats. One transaction first locks the row for this account and event, and checks the limit of four over all blocks. Then it locks the block, picks neighbouring seats that are free or past their time, and creates the order. It takes all the seats or none. At 100 requests a second for one block, the block is in use 50% of the time. If 200 people ask together, the last waits a second. When more are waiting, we say "busy, try another block". Ordinary events use the same transaction with exact seats. Their map may be a second old, so a click can fail. Then we show a fresh map.

**Paying.**

1. A short transaction checks that the hold is still valid, changes it to "paying" and notes a job: reserve the money, with this reference. From here the seats do not run out. An order has one open payment at a time.
2. A worker notes the time of sending and then sends the request once, outside any transaction. Requests above 80 a second wait in line, and their seats are already safe.
3. On "yes", one transaction marks the seats as sold and notes two jobs: collect the money, send the ticket.
4. The ticket does not wait for the collection, because collecting a live reservation does not fail. Both jobs are repeated until they succeed. The reference makes a second collection harmless, and a second email holds the same ticket. An alarm sounds if money is not collected within an hour, long before the 7 days end.
5. On "no", the buyer may try again in the time that is left. If none is left, the seats become free.

If the buyer pays one second before the end, step 1 decides, by the clock of the database. Taking seats past their time locks the same seat rows, so only one of the two can win.

## What breaks

- **No answer.** The seats stay in "paying". We do not send again, because that would start the 15 minutes again. We ask about the reference until the answer is final, at most 15 minutes after sending. "Never received" counts as "no", but the buyer gets a few extra minutes. Over the whole sale about 100 orders and 250 seats wait like this, and fewer at any one moment.
- **The result arrives twice, or late.** It only counts if the order is still paying with that reference. A reservation that no order needs is let go.
- **A machine dies between steps.** The job is in the database. If no time of sending is noted, another worker sends the request. If there is one, it only asks, as above.
- **The database fails.** The standby has every finished transaction. The gate closes for 30 seconds, places are kept, and holds are extended by the length of the pause.
- **All seats are held.** About 10,000 come back, because one in five people never pays. Stop letting people in and say: "All seats are taken for now. Some may return in the next minutes."
- **Other events.** The big event has its own database and servers, and its own share of the payment limit.

## Alternatives rejected

- **First come, first served.** Easy to explain, but it rewards scripts. The draw does not stop a person with many phones.
- **Exact seats at the biggest events.** Possible at this rate, but many clicks would fail and single seats would be left over.
- **Holds only in a cache.** Fast, but many caches can lose recent writes when they fail, depending on their settings. At this rate the database is fast enough.
- **One transaction around the payment.** At 80 payments a second and 2 seconds each, about 160 stay open. At 30 seconds it is 2,400, each with locks on its seats.
- **Free the seats on time, even during a payment.** Also safe, if a late "yes" is checked against the current holder and the reservation is let go. But somebody who pressed pay in time may lose the seats. I prefer to block a few seats for some minutes.
- **Take the money first and refund.** It costs 1% and angry buyers.
