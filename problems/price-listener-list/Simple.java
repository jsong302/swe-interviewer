import java.util.*;
import java.util.function.IntConsumer;

/** Keeps the listeners in an array that is replaced, never changed. */
class PriceFeed {
    private IntConsumer[] listeners = {};

    void join(IntConsumer listener) {
        IntConsumer[] next = Arrays.copyOf(listeners, listeners.length + 1);
        next[listeners.length] = listener;
        listeners = next;
    }

    void leave(IntConsumer listener) {
        listeners = Arrays.stream(listeners).filter(x -> x != listener).toArray(IntConsumer[]::new);
    }

    List<IntConsumer> listeners() { return new ArrayList<>(Arrays.asList(listeners)); }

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
