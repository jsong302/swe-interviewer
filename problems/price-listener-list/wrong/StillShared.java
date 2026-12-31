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
