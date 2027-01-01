# Model answer

**Understand first.** Two numbers decide everything: what a client is worth and what it needs. Prices change the first.
Trades change both. `calls` remembers only who was short at some moment and has not yet reached the target. So a price
that falls and comes back can leave a margin call behind.

**Bug 1, in `account`.** When a client holds nothing more in a product, the position is thrown away, and its result goes
with it. A client that lost money then looks richer than it is.
Put the result into the cash before removing the position, or keep the empty position.

**Bug 2, in `calls`.** The target is stored when the call opens. Rule 4 asks for the target of now. A client that
closes half of its position needs less, but its call stays open. Store only
that the call is open, and work out the target when it is needed.

**Expiry.** Three things happen together: the price moves, the positions go, and the results stay. All of it is one step.
An assistant that calls `price` first and closes the positions afterwards opens margin calls for a state that never
existed for rule 5. Looking too early is wrong as well: the contract may have protected another one, so a client can need
more after an expiry than before, even if the price did not move. Keep the name of the contract, because it
stays taken.

**Speed.** One price change costs clients times positions. In C++ each client also searches the open calls. Two
ideas matter most.

- Know who holds a contract. About a dozen are affected, not twelve thousand. Remove a holder whose lots are zero.
- Keep worth and need as running numbers. A trading firm holds thousands of contracts, so adding them up for every price
  is slow even if only the holders are looked at. A price change adds lots times the change to the worth. A trade
  changes the need of one product only.

Some shortcuts break rules. Working out the calls only when somebody asks misses whatever happened in between. Going
through the holders in the order of their trades writes the journal in the wrong order: sort those whose call opens
or ends by when they were added. The extra percentage must be rounded once for each client, so it cannot be added up from the
products.

A price change then costs a few additions for each holder. Calls that open or end add some sorting, and in C++ a search
in the ordered map of open calls. Running numbers can drift, so keep the places that change them few.

**Said out loud.** "I shared `calls`, `account` and rule 4, and asked only for the cause, not for a fix." "Your expiry
calls the price method. That is two steps, and rule 5 says one." "Before I accept the fast version, I want it compared
with the old one on random days, including the journal."
