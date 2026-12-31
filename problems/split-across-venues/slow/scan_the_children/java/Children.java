import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** All children ever sent. Every change to a child's open shares goes through here, to keep the counts right. */
class Children {
    private record Level(Venue venue, Side side, long price) {}

    private final List<Child> all = new ArrayList<>();
    private final Map<Order, Long> openFor = new HashMap<>();
    private final Map<Level, Long> openAt = new HashMap<>();

    Child send(Order order, Venue venue, long quantity, long price) {
        Child child = new Child(all.size() + 1, order, venue, quantity, price);
        all.add(child);
        count(child, child.open());
        return child;
    }

    void fill(Child child, long quantity) {
        child.fill(quantity);
        count(child, -quantity);
    }

    boolean finish(Child child, long total) {
        long before = child.open();
        if (!child.finish(total)) {
            return false;
        }
        count(child, child.open() - before);
        return true;
    }

    /** Returns null for an unknown number. */
    Child find(int number) {
        return number >= 1 && number <= all.size() ? all.get(number - 1) : null;
    }

    long openFor(Order order) {
        return openFor.getOrDefault(order, 0L);
    }

    /** Our open shares that count against what a venue shows. */
    long openAt(Venue venue, Side side, long price) {
        return all.stream()
                .filter(child -> child.venue == venue && child.order.side == side && child.price == price)
                .mapToLong(Child::open)
                .sum();
    }

    private void count(Child child, long change) {
        openFor.merge(child.order, change, Long::sum);
        openAt.merge(new Level(child.venue, child.order.side, child.price), change, Long::sum);
    }
}
