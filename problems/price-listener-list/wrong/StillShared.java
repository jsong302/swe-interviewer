// stage: 1
import java.util.*;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.IntConsumer;

/** Sends each price to everyone who listens. */
class PriceFeed {
    private final List<IntConsumer> listeners = new CopyOnWriteArrayList<>();

    void join(IntConsumer listener) { listeners.add(listener); }

    void leave(IntConsumer listener) { listeners.remove(listener); }

    List<IntConsumer> listeners() { return listeners; }

    void publish(int price) {
        for (IntConsumer listener : listeners) listener.accept(price);
    }
}

/** Connects the feed to the tests. Leave it as it is. */
class PriceDesk {
    private final PriceFeed feed = new PriceFeed();
    private final List<String> reached = new ArrayList<>();

    /** This listener leaves by itself as soon as it has received `most` prices. */
    void join(String name, int most) {
        feed.join(new IntConsumer() {
            private int received;

            @Override public void accept(int price) {
                reached.add(name);
                if (++received == most) feed.leave(this);
            }
        });
    }

    /** Returns the names that the price reached, in order. */
    List<String> publish(int price) {
        reached.clear();
        feed.publish(price);
        return reached;
    }

    int count() { return feed.listeners().size(); }

    /** A screen that asks for the listeners and then empties its list. */
    void emptyScreen() {
        try {
            feed.listeners().clear();
        } catch (UnsupportedOperationException e) {
            // The feed may refuse this.
        }
    }
}
