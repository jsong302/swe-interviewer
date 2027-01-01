## Short answer

"On Monday I find out which action is slow, for whom, and when. Then I measure where the time goes in those requests. Then I can say roughly what each idea could gain, and I pick one. If nothing matters to the traders, I say so and use the week elsewhere."

## Reasons

If the steps run one after another and nothing else changes, speeding up one step saves at most the time it takes. Suppose a slow request takes 300 ms:

- calculation: 40 ms
- 60 separate database queries of 3 ms each: 180 ms
- everything else: 80 ms

A calculation ten times faster saves 36 ms: 300 becomes 264. One query of 10 ms in place of the 60 saves 170 ms: 300 becomes 130. The second change may also be smaller, and the team stays in a language it knows.

Agree on a target with the traders, such as "99 of 100 requests under 150 ms at the opening". Without one, it is hard to know when to stop.

## The case against

The colleague who wants to wait has a point: faster code is often harder to read and to change. But some choices are expensive to change later: how often systems call each other, the format of stored data, how work is divided between threads. Those deserve a rough calculation at the start. And where speed is the product, as in some trading, the time budget is a requirement like any other.

The C++ colleague may also be right. If the calculation were 250 of the 300 ms, the rewrite would deserve a trial, after looking for a better method in the present language. And if requests queue for a busy processor, a faster calculation also shortens the queue, so it can save more than its own time.

## Example

A team speeds up a function that a profile shows at the top. Nobody notices any change. The profile counted only time on the processor, and the requests spent most of their time waiting for another service.

## Sounds right, is false

- **"The average is good, so users are fine."** If 2 of 100 requests take two seconds, a trader who makes 200 a day meets about four of them on average.
- **"Nobody should think about speed until the end."** Measuring before tuning is one thing. Ignoring how a design will behave at ten times the load is another.

## Fact and judgement

The limit on the gain is arithmetic, as long as the steps run in turn and nobody queues. What is fast enough is a decision for the people who use the service.
