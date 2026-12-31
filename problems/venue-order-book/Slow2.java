// stage: 3
import java.util.*;

class VenueBook {
    record Order(String firm, String side, long price, long size) {}

    final Map<Long, Order> orders = new HashMap<>();
    final Map<String, Set<Long>> ids = new HashMap<>();
    final Map<String, TreeMap<Long, Map<String, Long>>> levels =
        Map.of("B", new TreeMap<>(Comparator.reverseOrder()), "S", new TreeMap<>());

    void add(long id, String firm, String side, long price, long size) {
        orders.put(id, new Order(firm, side, price, size));
        ids.computeIfAbsent(firm, f -> new HashSet<>()).add(id);
        levels.get(side).computeIfAbsent(price, p -> new HashMap<>()).merge(firm, size, Long::sum);
    }

    boolean cancel(long id) {
        Order o = orders.remove(id);
        if (o == null) return false;
        ids.get(o.firm()).remove(id);
        var level = levels.get(o.side()).get(o.price());
        level.merge(o.firm(), -o.size(), Long::sum);
        if (level.get(o.firm()) == 0) level.remove(o.firm());
        if (level.isEmpty()) levels.get(o.side()).remove(o.price());
        return true;
    }

    int cancelFirm(String firm) {
        List<Long> all = List.copyOf(ids.getOrDefault(firm, Set.of()));
        for (long id : all) cancel(id);
        return all.size();
    }

    long[] best(String side) { return bestWithout(side, ""); }

    long[] bestWithout(String side, String firm) {
        for (var e : levels.get(side).entrySet()) {
            long size = 0;
            for (var f : e.getValue().entrySet()) if (!f.getKey().equals(firm)) size += f.getValue();
            if (size > 0) return new long[] {e.getKey(), size};
        }
        return new long[0];
    }
}
