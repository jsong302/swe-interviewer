import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Prices, and the position and the open shares of the desk. */
class Market {
    /** The numbers that we follow for each symbol. */
    enum What {
        PRICE,
        POSITION,
        OPEN
    }

    private final Map<What, Map<String, Ladder>> ladders = new EnumMap<>(What.class);

    Market() {
        for (What what : What.values()) {
            ladders.put(what, new HashMap<>());
        }
    }

    Ladder ladder(What what, String symbol) {
        return ladders.get(what).computeIfAbsent(symbol, s -> new Ladder(what == What.PRICE ? null : Long.valueOf(0)));
    }

    /** Takes the new number, or null if it is not known. Returns the conditions with another value. */
    List<Condition> set(What what, String symbol, Long number) {
        return ladder(what, symbol).moveTo(number);
    }

    List<Condition> add(What what, String symbol, long shares) {
        Ladder ladder = ladder(what, symbol);
        return ladder.moveTo(ladder.number() + shares);
    }
}
