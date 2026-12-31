# Model answer

**The idea.** Treat the carrier as one more site. A port is then an ordinary link between its site and the
carrier. First join what the existing links connect. Then go through everything for rent from cheap to
expensive, and take a link only if its two ends cannot reach each other yet.

**Why cheap first is right.** Look at any split of the sites into two groups that are not yet connected. Some
link must cross the split, and swapping the one that was chosen for the cheapest one never costs more. So the
cheapest link between two separate groups is always safe to take.

**The carrier is optional.** This is the part that is easy to miss. With the carrier as a site, the method insists on
reaching it, and so it always rents at least one port. So solve the problem twice, once
without the carrier and once with it, and keep the cheaper plan.

**Equal prices.** Sort by price, then by number. Whatever order links of the same price are taken in, the groups at the end
of that price are the same. So the lowest numbers first give the smallest list, and do no harm later. Between the two plans, the one without ports has the smaller list when prices are equal. Adding
the carrier can only make an offer useless, never useful, so the plan with ports holds some of the same offers and then the
higher numbers of the ports.

**Who can reach whom.** Keep a parent for each site, and let the top of the chain stand for the group. Attach the
smaller group to the larger one, and shorten the chain while walking it. A question then takes close to constant time on average.

**Cost.** Sorting takes `m log m` for `m` offers and ports. On top of that, each site is set up once, and each existing link and
each offer or port asks one question about groups. Memory grows with the number of sites plus `m`.

**Traps**

- Rewriting the group number of every site at each join, or searching the network before each offer. Both take far too long
  with 30,000 sites.
- Chains of parents that are neither shortened nor kept short by size. In an unlucky order they grow as long as the number of
  sites, and in Python a recursive walk up can then pass the recursion limit.
- Sorting by price alone. In C++, `std::sort` may then put equal prices in any order.
- A port price of 0 means that there is no port, not that it is free.
- One site, or sites that are all joined already: the answer is `[0]`, not an empty list.
- The total can pass 32 bits.

**Worth saying out loud.** "Everything in the cheapest plan is needed. If one rented link fails, some sites are cut off.
I would ask what the firm wants to survive before I ordered anything."
