# Model answer

**What is wrong.** `operator[]` of a `std::map` does not report a missing key. It adds the key with an empty value, here 0, and returns a reference to it. So reading with it can write.

- `volume` adds a client with a volume of 0. The list shows it, and the average is divided by one client too many.
- `limit` adds an entry too, and then stores the usual limit in it. From then on it looks like the client's own limit, and a new usual limit has no effect on it.
- `trade` takes the reference before it decides. A refused trade leaves the client behind with 0.

**The repair.** In `limit` and `volume`, use `find`, and return the usual limit or 0 when nothing is there. In `trade`, decide first, and use `operator[]` only once the trade is accepted. There it is the right tool: a missing client should start at 0.

Then make every function that only answers `const`. `operator[]` is not a `const` function, so the compiler now rejects this mistake in all of them.

**A tempting patch.** Leaving clients with a volume of 0 out of the list cures one report. The average stays wrong, and so does the limit.

**Other tools.** `contains` is clear, but followed by `at` it searches twice. `at` alone throws an exception for a missing key. That is right when a missing key is a fault, but here it is normal.

**Two readers.** The standard library allows several threads to call `const` functions of a container at the same time. With `operator[]`, two calls to `volume` may both insert. That is a data race, and can damage the map, even though each thread only asks a question.

**In production.** The sign is a container that grows with the number of questions and not with the number of trades. Compare its size with the clients in the trade log. `std::unordered_map` has the same `operator[]`, and there an insertion may also rehash, which invalidates iterators.
