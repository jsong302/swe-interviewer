// stage: 1
import java.util.*;

/** Share positions at average cost. Money is in whole cents. */
class PositionBook {
    private static final class Position {
        long qty;
        long cost;
    }

    private final long commission; // hundredths of a cent per share
    private final Map<String, Position> positions = new HashMap<>();
    private long profit;

    PositionBook(long commission) {
        this.commission = commission;
    }

    void buy(String symbol, long qty, long price) {
        Position pos = positions.computeIfAbsent(symbol, s -> new Position());
        pos.qty += qty;
        pos.cost += qty * price + commissionFor(qty);
    }

    long sell(String symbol, long qty, long price) {
        Position pos = positions.get(symbol);
        long released = divide(qty * divide(pos.cost * 100, pos.qty), 100);
        long made = qty * price - commissionFor(qty) - released;
        pos.qty -= qty;
        pos.cost -= released;
        profit += made;
        return made;
    }

    void split(String symbol, long ratio) {
        Position pos = positions.get(symbol);
        if (pos != null) {
            pos.qty *= ratio;
        }
    }

    Long averageCost(String symbol) {
        Position pos = positions.get(symbol);
        if (pos == null || pos.qty == 0) {
            return null;
        }
        return unitCost(pos);
    }

    long openCost(String symbol) {
        Position pos = positions.get(symbol);
        return pos == null ? 0 : pos.cost;
    }

    long realised() {
        return profit;
    }

    private long unitCost(Position pos) {
        return divide(pos.cost, pos.qty);
    }

    private long commissionFor(long qty) {
        return divide(qty * commission, 100);
    }

    /** Division rounded half up, for amounts that are not negative. */
    private static long divide(long amount, long by) {
        return (2 * amount + by) / (2 * by);
    }
}
