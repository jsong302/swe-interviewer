# Model answer

**The idea.** For each currency, keep the largest amount that the conversions made so far can give. One round
tries every offer once, from the amounts of the round before, and keeps the better of the old and the new amount.
After `most` rounds, the entry for `target` is the answer. The last round that raised it is the smallest number of
conversions, because an earlier round would already have shown the same amount.

**Why the largest amount is enough.** Rounding makes it tempting to keep every amount a route can give. It is not needed.
With more money in hand, every offer is still open, because `least` is only a lower bound, and no offer
returns less, because rounding down never turns a larger number into a smaller one. So for the same currency and the same
number of conversions, a smaller amount can never finish ahead.

**Why the count matters.** The money can grow on a round trip, so there may be no final best route, only a best one for
each number of conversions. That is why each round must read a copy from the round before. Changing one list in place
lets several conversions happen in one round.

**Cost.** `most` rounds over all offers: 4,000,000 small steps at the limits. The memory is two amounts for each currency.
If a round changes nothing, no later round can, so stop.

**Traps**

- Multiplying rates along a route and rounding once. The result is too high, and the wrong route may win.
- Refusing to visit a currency twice. A round trip may earn money, or lift the amount to the `least` of a good offer.
- Decimals. An amount times a rate can pass 10^17, where a `double` no longer holds every whole number. The
  product fits in 64 bits: it is below 10^18 + 10^6, because the result is at most 10^12.
- Forgetting that keeping the cash is also allowed when `start` and `target` are the same.
- Settling each currency once, from the largest amount down. That needs amounts that never grow along a route.

**Worth saying out loud.** "I compare amounts only within one currency, never across currencies. If the desk also wanted the
route, I would store, for each round and currency, the offer that was used, and walk back from the end. Real
offers also have a largest size. Then more money is no longer always better in one conversion, and this argument needs
another look."
