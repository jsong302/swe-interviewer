// stage: 1
import java.util.*;

/** A symbol is treated as a group that holds only itself, so there is one kind of limit. */
class LimitCheck {
    private record Order(String symbol, String side, long left) {}

    /** Our position in one symbol, and what may still trade on each side. */
    private record Exposure(long position, long buys, long sells) {
        /** All buys and no sells trade, or the other way round. No other mix ends further from 0. */
        long worst() { return Math.max(Math.abs(position) + buys, Math.abs(position) + sells); }

        /** After an order of this size opens. A negative size takes it back. */
        Exposure withOrder(String side, long size) {
            return side.equals("B") ? new Exposure(position, buys + size, sells) : new Exposure(position, buys, sells + size);
        }

        Exposure withTrade(String side, long size) {
            Exposure rest = withOrder(side, -size);
            return new Exposure(position + (side.equals("B") ? size : -size), rest.buys, rest.sells);
        }
    }

    /** A limit on the total of one or more symbols. */
    private static final class Group {
        long limit;
        long worst;

        Group(long limit, long worst) {
            this.limit = limit;
            this.worst = worst;
        }
    }

    private static final class Symbol {
        Exposure exposure;
        final List<Group> groups = new ArrayList<>(); // its own limit first

        Symbol(Exposure exposure) { this.exposure = exposure; }

        /** The only place where an exposure changes, so every total moves with it. */
        void set(Exposure after) {
            long rise = after.worst() - exposure.worst();
            exposure = after;
            for (Group group : groups) group.worst += rise;
        }
    }

    private final Map<String, Symbol> symbols = new HashMap<>();
    private final Map<String, Group> groups = new HashMap<>(); // by the name of a symbol or a group
    private final Map<Long, Order> open = new HashMap<>();

    LimitCheck(Map<String, Long> limits, Map<String, Long> positions) {
        for (String name : limits.keySet()) {
            symbols.put(name, new Symbol(new Exposure(positions.getOrDefault(name, 0L), 0, 0)));
            addGroup(name, List.of(name), limits.get(name));
        }
    }

    void addGroup(String name, List<String> members, long limit) {
        Group group = new Group(limit, 0);
        groups.put(name, group);
        for (String member : members) {
            Symbol symbol = symbols.get(member);
            group.worst += symbol.exposure.worst();
            symbol.groups.add(group);
        }
    }

    boolean send(long id, String symbolName, String side, long size) {
        Symbol symbol = symbols.get(symbolName);
        Exposure after = symbol.exposure.withOrder(side, size);
        long rise = after.worst() - symbol.exposure.worst();
        if (rise > 0) {
            for (Group group : symbol.groups) {
                if (group.worst + rise > group.limit) return false;
            }
        }
        open.put(id, new Order(symbolName, side, size));
        symbol.set(after);
        return true;
    }

    long worst(String name) {
        return groups.get(name).worst;
    }

    void fill(long id, long size) {
        Order order = open.remove(id);
        if (order == null) return;
        if (order.left > size) open.put(id, new Order(order.symbol, order.side, order.left - size));
        Symbol symbol = symbols.get(order.symbol);
        symbol.set(symbol.exposure.withTrade(order.side, size));
    }

    void cancel(long id) {
        Order order = open.remove(id);
        if (order == null) return;
        Symbol symbol = symbols.get(order.symbol);
        symbol.set(symbol.exposure.withOrder(order.side, -order.left));
    }

    void setLimit(String name, long limit) {
        groups.get(name).limit = limit;
    }
}
