import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Set;

/** Finds the item behind a symbol. */
class Symbols {
    /** Every item that ever had the symbol. Which of them has it at a given time is up to their histories. */
    private final Map<String, Set<Item>> everUsed = new HashMap<>();

    void note(String symbol, Item item) {
        everUsed.computeIfAbsent(symbol, s -> new LinkedHashSet<>()).add(item);
    }

    /** Returns null if no item uses the symbol at that time. */
    Item find(String symbol, long time) {
        Item best = null;
        long bestSince = 0;
        for (Item item : everUsed.getOrDefault(symbol, Set.of())) {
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
