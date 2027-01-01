// stage: 1
import java.math.BigDecimal;
import java.util.*;

/** Adds up the lots that wait at each price. */
class LotsAtEachPrice {
    private final Map<BigDecimal, Long> waiting = new HashMap<>();

    void add(String price, long lots) {
        waiting.merge(new BigDecimal(price.length() > 1 ? price.replaceAll("0+$", "") : price), lots, Long::sum);
    }

    long at(String price) {
        return waiting.getOrDefault(new BigDecimal(price.length() > 1 ? price.replaceAll("0+$", "") : price), 0L);
    }

    /** One line for each price, from the lowest to the highest. */
    List<String> report() {
        List<BigDecimal> prices = new ArrayList<>(waiting.keySet());
        Collections.sort(prices);
        List<String> lines = new ArrayList<>();
        for (BigDecimal price : prices) {
            lines.add(price.toPlainString() + " " + waiting.get(price));
        }
        return lines;
    }
}
