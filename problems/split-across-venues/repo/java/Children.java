import java.util.ArrayList;
import java.util.List;

/** All children ever sent. */
class Children {
    private final List<Child> all = new ArrayList<>();

    Child send(Order order, Venue venue, long quantity, long price) {
        Child child = new Child(all.size() + 1, order, venue, quantity, price);
        all.add(child);
        return child;
    }

    /** Returns null for an unknown number. */
    Child find(int number) {
        return number >= 1 && number <= all.size() ? all.get(number - 1) : null;
    }

    long openFor(Order order) {
        return all.stream().filter(child -> child.order == order).mapToLong(Child::open).sum();
    }

    /** Our open shares that count against what a venue shows. */
    long openAt(Venue venue, Side side, long price) {
        return all.stream()
                .filter(child -> child.venue == venue && child.order.side == side && child.price == price)
                .mapToLong(Child::open)
                .sum();
    }
}
