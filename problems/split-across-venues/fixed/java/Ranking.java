import java.util.Collection;
import java.util.Comparator;
import java.util.List;

/** Which venues suit an order. */
class Ranking {
    private Ranking() {}

    /** The venues within the order's limit, best price after fees first. Equal ones keep the order given. */
    static List<Venue> bestFirst(Order order, Collection<Venue> venues) {
        Side side = order.side;
        Comparator<Venue> byMoney =
                Comparator.comparingLong(venue -> side.afterFee(venue.quote(side).price(), venue.fees.current()));
        return venues.stream()
                .filter(venue -> venue.quote(side) != null && side.accepts(venue.quote(side).price(), order.limit))
                .sorted(side == Side.BUY ? byMoney : byMoney.reversed())
                .toList();
    }
}
