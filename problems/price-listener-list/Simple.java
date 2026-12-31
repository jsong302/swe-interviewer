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
    /** Leaves by itself as soon as it has received `most` prices. */
    private class Trader implements IntConsumer {
        private final String name;
        private final int most;
        private int received;

        Trader(String name, int most) { this.name = name; this.most = most; }

        @Override public void accept(int price) {
            reached.add(name + " " + price);
            if (++received == most) feed.leave(this);
        }

        @Override public String toString() { return name; }
    }

    private final PriceFeed feed = new PriceFeed();
    private final List<String> reached = new ArrayList<>();

    void join(String name, int most) { feed.join(new Trader(name, most)); }

    /** Returns who received which price, in order. */
    List<String> publish(int price) {
        reached.clear();
        feed.publish(price);
        return reached;
    }

    List<String> names() {
        List<String> names = new ArrayList<>();
        for (IntConsumer listener : feed.listeners()) names.add(listener.toString());
        return names;
    }

    /** A screen that asks for the listeners, then changes and empties its list. */
    void openScreen() {
        List<IntConsumer> shown = feed.listeners();
        try {
            shown.replaceAll(listener -> price -> {});
        } catch (UnsupportedOperationException e) {
            // The list may refuse this.
        }
        try {
            shown.clear();
        } catch (UnsupportedOperationException e) {
            // And this.
        }
    }
}
