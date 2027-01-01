# Margin desk

A broker's clients trade futures. A future is a contract to buy or sell something in a later month, at a price fixed
today. The broker has to pay if a client cannot, so every client must leave enough money with it. That money is called
margin. This program knows the money and the trades of each client, works out how much each one needs, and records when a
client is short of money and has to send more. That is a *margin call*.

Every contract belongs to a product: the contracts `WHEAT-MAR` and `WHEAT-MAY` may belong to the product `WHEAT`.
Contracts are traded in lots. Lots above zero were bought, lots below zero were sold. A client can sell what it does not
have.

Everything is in memory and single-threaded. All money is in whole cents. A price is for one lot and is above zero.
Prices, rates, spreads and amounts are at most 1,000,000,000, and one trade has at most 100 lots, bought or sold. A
program is asked to do at most 200,000 things in its life, so all totals fit in 64 bits. Names have no spaces. A product,
a contract and a client may have the same name.

## Methods

| Method | Meaning |
|---|---|
| `MarginDesk(extra)` | `extra` is a whole percentage from 0 to 100, used in rule 3 |
| `addProduct(product, rate, spread)` | Adds a product with its two amounts for rule 2. `rate` is at least 1, and `spread` is from 0 to `rate`. |
| `addContract(contract, product, price)` | Adds a contract with its first price. Also returns false if the product is unknown. |
| `addClient(client)` | Adds a client without money |
| `deposit(client, amount)` | The client pays money in. `amount` is at least 1. |
| `withdraw(client, amount)` | The client wants money back. Returns false if its worth would be below its target afterwards. `amount` is at least 1. |
| `trade(client, contract, lots, price)` | The client has bought or sold. `lots` is never 0. The trade is made already, so it is never refused for lack of money. |
| `price(contract, price)` | The latest price of a contract is now `price` |
| `status(client)` | Three numbers: the client's worth, its need, and the amount of its margin call, which is 0 without one. Three zeros for an unknown client. |
| `openCalls(count)` | The first `count` open margin calls as `"<client> <amount>"`, the one opened first at the front, or all of them if there are fewer. `count` is at least 1. |
| `journal(since)` | The journal without its first `since` lines, and an empty list if there are no more. `since` is from 0 to 1,000,000. |

Methods that add something return false, and change nothing, if the name is taken. Every other method that returns true or
false gives false, and changes nothing, if a name in it is unknown.

## Files

- `desk`, in Java and C++ `MarginDesk` and `margin_desk`: the methods above
- `product`: the two amounts of a product
- `contract`: one contract and its latest price
- `position`: what one client holds in the contracts of one product
- `account`: the money and the positions of one client
- `calls`: which margin calls are open
- `journal`: the record of the day

## Rules

1. **Worth.** A client's worth is all the money it paid in, less all it took out, plus the result of each of its trades:
   lots times (latest price of the contract minus price of the trade). It can be below zero. A trade does not change the
   latest price of the contract.
2. **Need.** Bought and sold lots of one product partly protect each other, even in different contracts. Take the
   contracts of a product in which the client has lots above zero and add those lots up. Do the same for the lots below
   zero, ignoring the sign. Each bought lot forms a pair with one sold lot as long as there are both. A pair needs
   `spread`, and every lot left over needs `rate`. The client's need is the sum over all products.
3. **Target.** The target is the need plus `extra` percent of it. That extra part is worked out once, from the whole need
   of the client, and is rounded up to a whole cent.
4. **Margin calls.** A margin call opens when the worth of a client is below its need. It ends when the worth is at least
   the target. Until then it stays open and keeps its place in the list. Its amount is the target minus the worth. Worth,
   need and target are always those of now.
5. **One step.** Each use of a method is one step. What lies between its beginning and its end does not count. After every
   step all margin calls are up to date, whether somebody asks or not. If one step opens or ends the margin calls of
   several clients, it does so in the order in which the clients were added.
6. **Journal.** Each opening writes the line `CALL <client> <amount>`, with the amount at that moment, and each ending
   writes `MET <client>`.
