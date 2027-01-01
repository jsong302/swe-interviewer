# Model answer

## The bug

The program gives back whole calls only. At 10 calls a second, 198 ms are worth 1.98 calls. The division gives 1, and then the time is moved to now. The 0.98 is gone, and with it 98 ms of waiting.

Now the report makes sense. With calls every 99 ms, the first is worth 0.99, so nothing is added and the time stays. The second is worth 1.98, one call is added and almost another is lost. So every second call fails. With calls every 100 ms there is no remainder. With a call every ms, the program sees the first whole call almost at once, so very little is lost. Rounding down also explains why nobody ever got too much.

The check `added > 0` protects times that are worth less than one call, and misses the rest of the longer ones.

## The fix

Keep the allowance in thousandths of a call. Each ms then adds exactly `perSecond` thousandths, and a call costs 1,000. All of these are whole numbers, so no remainder exists and the time can always be moved to now. The largest product is 10 to the power 16, which fits in 64 bits.

## Traps

- **Moving the time forward only by what the added calls are worth.** At 10 a second this works. At 3 a second a call is worth 333.33 ms, which is not a whole number, so the error comes back in the other direction and clients slowly get too much.
- **Keeping the remainder when the allowance is full.** An allowance above `burst` must be dropped completely, parts included.
- **Decimals.** Ten times 0.1 added up is a little less than 1, so a call that is due is refused.
- **Rounding up or to the nearest.** Clients then get more than the limit.

A strong candidate says: "Time goes in and allowance comes out. Where does time go in without coming out?"

## The review

- **Who is counted?** The account is known at that point, but the change counts a free text from the request. Anybody can get round the limit.
- **What can happen between two steps?** Another server can read the same number between `get` and `set`. Use one `add` and compare its result.
- **What if the store is away?** Catch the error, let the call through and raise an alarm. Give each command a short wait too, because an error after 5 seconds is still an outage.
- **What is left behind?** There is a new key per client and minute, for ever. Keep each for two minutes.

One point is not a fault here: a client can use its whole limit at the end of one minute and again at the start of the next. The rule allows it. Still, say aloud that the service must carry twice the limit for a short time.
