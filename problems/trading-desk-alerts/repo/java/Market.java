import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;

/** Prices, and the position and the open shares of the desk. */
class Market {
    /** The numbers that we follow for each symbol. */
    enum What {
        PRICE,
        POSITION,
        OPEN
    }

    private final Map<What, Map<String, Long>> numbers = new EnumMap<>(What.class);

    Market() {
        for (What what : What.values()) {
            numbers.put(what, new HashMap<>());
        }
    }

    /** Returns null for a price that we do not know. */
    Long number(What what, String symbol) {
        Long number = numbers.get(what).get(symbol);
        return number == null && what != What.PRICE ? Long.valueOf(0) : number;
    }

    void set(What what, String symbol, long number) {
        numbers.get(what).put(symbol, number);
    }

    void forget(What what, String symbol) {
        numbers.get(what).remove(symbol);
    }
}
