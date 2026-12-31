import java.util.HashMap;
import java.util.Map;

/** Shares each client holds in each symbol, and shares that could still be filled. */
class Positions {
    /** One client in one symbol. `held` below zero means sold short. */
    record Line(long held, long buying, long selling) {
        static final Line EMPTY = new Line(0, 0, 0);

        Line open(Order.Side side, long shares) {
            return side == Order.Side.BUY
                    ? new Line(held, buying + shares, selling)
                    : new Line(held, buying, selling + shares);
        }

        Line fill(Order.Side side, long shares) {
            Line left = open(side, -shares);
            return new Line(held + side.sign() * shares, left.buying, left.selling);
        }

        /** The largest position, long or short, that the open shares could lead to. */
        long worst() {
            return Math.max(Math.abs(held + buying), Math.abs(held - selling));
        }
    }

    private final Map<String, Map<String, Line>> lines = new HashMap<>();

    /** More shares can be filled, or fewer when `shares` is below zero. */
    void open(String client, String symbol, Order.Side side, long shares) {
        put(client, symbol, line(client, symbol).open(side, shares));
    }

    void fill(String client, String symbol, Order.Side side, long shares) {
        put(client, symbol, line(client, symbol).fill(side, shares));
    }

    Map<String, Line> of(String client) {
        return lines.getOrDefault(client, Map.of());
    }

    Line line(String client, String symbol) {
        return of(client).getOrDefault(symbol, Line.EMPTY);
    }

    private void put(String client, String symbol, Line line) {
        lines.computeIfAbsent(client, c -> new HashMap<>()).put(symbol, line);
    }
}
