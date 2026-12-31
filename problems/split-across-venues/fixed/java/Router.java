import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Splits orders across venues and tracks what became of them. */
class Router {
    private final Map<String, Venue> venues = new LinkedHashMap<>();
    private final Map<String, Order> orders = new HashMap<>();
    private final Children children = new Children();
    private final Ledger ledger = new Ledger();

    boolean addVenue(String name, long fee, long lot) {
        return venues.putIfAbsent(name, new Venue(name, fee, lot)) == null;
    }

    boolean addTier(String venue, long volume, long fee) {
        Venue found = venues.get(venue);
        return found != null && found.fees.addTier(volume, fee);
    }

    void quote(String venue, String side, long price, long size) {
        Venue found = venues.get(venue);
        if (found != null) {
            found.show(Side.of(side), new Venue.Quote(price, size));
        }
    }

    List<String> submit(String order, String side, long quantity, long limit) {
        if (orders.containsKey(order)) {
            return List.of();
        }
        orders.put(order, new Order(Side.of(side), quantity, limit));
        return route(order);
    }

    List<String> route(String order) {
        Order found = orders.get(order);
        if (found == null) {
            return List.of();
        }
        List<String> sent = new ArrayList<>();
        for (Venue venue : Ranking.bestFirst(found, venues.values())) {
            Venue.Quote quote = venue.quote(found.side);
            long available = quote.size() - children.openAt(venue, found.side, quote.price());
            long quantity = venue.wholeLots(Math.min(notSent(found), available));
            if (quantity > 0) {
                sent.add(children.send(found, venue, quantity, quote.price()).toString());
            }
        }
        return sent;
    }

    boolean fill(int child, String fillId, long quantity) {
        Child found = children.find(child);
        if (found == null || quantity > found.open() || !ledger.record(found, fillId, quantity)) {
            return false;
        }
        children.fill(found, quantity);
        found.venue.takeOff(found.order.side, found.price, quantity);
        return true;
    }

    boolean done(int child, long total) {
        Child found = children.find(child);
        return found != null && children.finish(found, total);
    }

    /** Shares filled, shares open, shares not sent, and money. */
    long[] status(String order) {
        Order found = orders.get(order);
        if (found == null) {
            return new long[4];
        }
        return new long[] {ledger.filled(found), children.openFor(found), notSent(found), ledger.money(found)};
    }

    private long notSent(Order order) {
        return order.quantity - ledger.filled(order) - children.openFor(order);
    }
}
