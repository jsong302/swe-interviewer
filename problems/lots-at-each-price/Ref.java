import java.math.BigDecimal;
import java.util.*;

/** Adds up the lots that wait at each price. */
class LotsAtEachPrice {
    private final NavigableMap<BigDecimal, Long> waiting = new TreeMap<>(); // the lowest price first

    void add(String price, long lots) {
        waiting.merge(parse(price), lots, Long::sum);
    }

    long at(String price) {
        return waiting.getOrDefault(parse(price), 0L);
    }

    /** One line for each price, from the lowest to the highest. */
    List<String> report() {
        List<String> lines = new ArrayList<>();
        waiting.forEach((price, lots) -> lines.add(price.toPlainString() + " " + lots));
        return lines;
    }

    /** Prices with the same value get the same form, however they were written. */
    private static BigDecimal parse(String price) {
        return new BigDecimal(price).stripTrailingZeros();
    }
}
