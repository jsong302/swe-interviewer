# Model answer

There are two faults, and each one hides the other. Repairing only one gives a different wrong report.

**The shared array.** The class has a single `months` array and fills it again for every call. Each `Spread` keeps a reference to that array, not a copy. When the next trade arrives, the months of every key in the map change as well. So old lines show the months of the newest call.

**Comparing arrays.** In Java, `equals` on an array asks whether both sides are the same array. `hashCode` on an array also has nothing to do with the contents. While all keys share one array, every spread of an exchange looks the same, so their lots are added together. After copying the array, the opposite happens: no two keys are ever equal, so each trade gets its own line and `volume` returns 0.

**The repair.** The small one copies the array in the constructor and uses `Arrays.equals` and `Arrays.hashCode`. The better one removes the array. A record with an exchange and two numbers gets the right `equals`, `hashCode` and immutability from the language. A record with an array field would have the old fault again.

**The rules behind it.** Equal objects must have equal hash codes. A key must not change in a way that affects `equals` or `hashCode` while it is in the map. The map keeps the entry where the old hash code put it, so a changed key can usually not be found again.

**In production.** Nothing fails loudly. The total over all lines can still be right while each line is wrong, so a check of the total alone does not find it. Compare each line with the figures from the exchange.

**About creating fewer objects.** The old code created a `Spread` for each call anyway, so the shared array saved little. A strong candidate says: "I would measure the allocation first. If it matters, I give each exchange a number and pack it with both months into one `long`."
