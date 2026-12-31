// stage: 2
import java.util.*;

class LimitCheck {
    private static final class Symbol {
        long limit, position, buys, sells;
        final List<String> groups = new ArrayList<>();

        long worst() { return Math.max(position + buys, sells - position); }
    }

    private record Group(List<String> members, long limit) {}

    private final Map<String, Symbol> symbols = new HashMap<>();
    private final Map<String, Group> groups = new HashMap<>();

    LimitCheck(Map<String, Long> limits, Map<String, Long> positions) {
        limits.forEach((name, limit) -> {
            Symbol symbol = new Symbol();
            symbol.limit = limit;
            symbol.position = positions.getOrDefault(name, 0L);
            symbols.put(name, symbol);
        });
    }

    void addGroup(String name, List<String> members, long limit) {
        groups.put(name, new Group(members, limit));
        for (String member : members) symbols.get(member).groups.add(name);
    }

    long worst(String name) {
        Group group = groups.get(name);
        if (group == null) return symbols.get(name).worst();
        long total = 0;
        for (String member : group.members) total += symbols.get(member).worst();
        return total;
    }

    boolean send(long id, String name, String side, long size) {
        Symbol symbol = symbols.get(name);
        long before = symbol.worst();
        add(symbol, side, size);
        if (symbol.worst() <= before) return true;
        boolean fits = symbol.worst() <= symbol.limit;
        for (String group : symbol.groups) fits = fits && worst(group) <= groups.get(group).limit;
        if (!fits) add(symbol, side, -size);
        return fits;
    }

    private static void add(Symbol symbol, String side, long size) {
        if (side.equals("B")) symbol.buys += size;
        else symbol.sells += size;
    }
}
