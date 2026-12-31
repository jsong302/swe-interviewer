import java.util.Collection;

/** Finds the item behind a symbol. */
class Symbols {
    private final Collection<Item> items;

    /** The items must come in the order they were added. */
    Symbols(Collection<Item> items) {
        this.items = items;
    }

    /** Returns null if no item uses the symbol at that time. */
    Item find(String symbol, long time) {
        Item best = null;
        long bestSince = 0;
        for (Item item : items) {
            Fact fact = item.history(Resolver.SYMBOL).at(time);
            if (fact == null || !symbol.equals(fact.value()) || !item.lifetime.covers(time)) {
                continue;
            }
            if (best == null || fact.time() > bestSince) {
                best = item;
                bestSince = fact.time();
            }
        }
        return best;
    }
}
