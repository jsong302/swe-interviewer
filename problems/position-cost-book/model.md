# Model answer

## The bug

`sell` multiplies the quantity by the average cost, and that average has already been rounded to a cent for display. Each sale can therefore be wrong by up to half a cent **per share**. On 10,000 shares that is up to 50 dollars. The error does not vanish: what is left in the cost stays behind when the position is empty, and joins the next purchase of the same symbol.

The fix is to round once, at the end: multiply the total cost by the quantity sold, then divide by the quantity held. When everything is sold, that gives exactly the total cost, so no special case is needed. It costs nothing extra. The product needs a wide integer, and the stated limits fit in 64 bits.

**Traps**

- Releasing the whole cost only on the last sale makes the empty position agree with the bank, but each partial sale still reports the wrong profit.
- Keeping two more digits in the average makes the error smaller, not zero.
- Rounding what remains, instead of what is taken out, gives a different cent when the share falls exactly on half a cent.

A strong candidate says: "Money is conserved here. Everything paid must leave as cost, so I will check that sum after each call." They then find a tiny failing case, such as three shares bought for 100 cents in total.

## The change

- **Busy symbols never reload.** Each hit moves the time forward, so the age is measured from the last use and not from the load.
- **An outage removes what is needed.** The old record is deleted before the load that may fail. Keep it, and replace it only after success.
- **One lock covers the slow call.** While one symbol loads, every order thread waits, even for symbols already in memory. Use one lock per symbol, and check again after getting it, so that a symbol is still loaded only once.
- **Unknown symbols are not remembered.** Each repeat of a mistyped symbol uses up the limited calls to the service. Remember "not found" for the same 60 seconds.

A strong reviewer ranks these: wrong data and stopped trading come first, wasted calls second. They also ask how the team would notice an old record in use, and suggest a count of failed loads and the age of the oldest record. Remembering unknown symbols lets clients grow the map, so a size limit is a sensible next step.
