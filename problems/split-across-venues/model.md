# Model answer

**Understand first.** The state of an order lives in three places. The child knows what is open, the ledger knows what
was filled, and the venue knows what it shows. The rules only hold if all three agree after every message.

**Bug 1, in `child`.** A child that is done reports nothing as open. But the venue may have filled shares that it has not
reported yet. The router counts those as free and sends them again. When the late report comes, it refuses it. The fix
is that a done child has `total` minus `filled` open. Keeping everything open until the last report is wrong the other
way: the shares beyond `total` must be free at once.

**Bug 2, in `ledger`.** Repeats are found by looking for the fill id among the fills of the order. Ids are unique only
within a venue, so two venues can use the same id for the same order, and the second real fill is refused. The key is
the venue and the id. One set of ids for the whole router would make it worse.

**Fees.** The fee is needed at two moments: for the ranking, as the fee of the next share, and for a fill, when it is
accepted. Charge the fill after the check for repeats, or a repeat moves the volume. Store the money with the fill, and
never work it out again from the present fee. A fill that passes a tier is split there. For a seller the fee is taken
off, so pass the total fee through the same function in `side`.

**Speed.** One call to `route` asks two questions for each venue: how much is open there, and how much of the order is
not sent. Both add up all children or all fills again. Keep running totals instead: open shares by order, open shares
by venue, side and price, and filled shares and money by order. The search for a repeat becomes a set. A call then costs
about as much as ranking a few venues, whatever the number of children.

Two shortcuts break rules. Open shares counted by venue alone are wrong as soon as the price moves, because children at
the old price no longer count against the new quote, and count again if the price returns. A ranking that is kept from
the last quote is wrong after a fill, because the fill can change the fee.

Every change to the open shares should go through one class. Sending adds, a fill subtracts, and `done` subtracts only
the shares beyond `total`. A refused message must not reach the totals at all.

**Said out loud.** "I gave the assistant `ledger`, `venue` and rule 6, because the order of the two checks matters." "It
suggests one number per venue. Rule 5 says at the same price, so I am turning that down." "Let me run both versions on
random calls before I trust this."
