import java.util.LinkedHashSet;
import java.util.Set;

/** Finds the item behind a symbol. */
class Symbols {
    private final Set<Item> items = new LinkedHashSet<>();

    void note(String symbol, Item item) {
        items.add(item);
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
            boolean isBetter = best == null
                    || fact.time() > bestSince
                    || (fact.time() == bestSince && item.order < best.order);
            if (isBetter) {
                best = item;
                bestSince = fact.time();
            }
        }
        return best;
    }
}
