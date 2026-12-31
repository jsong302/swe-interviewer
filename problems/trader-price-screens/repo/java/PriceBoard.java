import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Builds order books from exchange messages and tells screens what has changed. */
class PriceBoard {
    private final Map<String, Channel> channels = new HashMap<>();
    private final Map<String, Channel> channelOf = new HashMap<>();  // by symbol
    private final Map<String, Book> books = new HashMap<>();
    private final Screens screens = new Screens();

    void addSymbol(String channelName, String symbol) {
        Channel channel = channels.computeIfAbsent(channelName, name -> new Channel());
        channel.add(symbol);
        channelOf.put(symbol, channel);
        books.put(symbol, new Book(symbol));
    }

    // Messages from the exchange

    void update(String channelName, long number, String symbol, String side, long price, long size) {
        Channel.Arrival arrival = channels.get(channelName).arrive(number);
        if (arrival == Channel.Arrival.OLD) {
            return;
        }
        Book book = books.get(symbol);
        if (arrival == Channel.Arrival.AFTER_GAP) {
            book.onGap();
        }
        book.onUpdate(new LevelUpdate(number, LevelUpdate.Side.valueOf(side), price, size));
        show(symbol);
    }

    boolean snapshot(String symbol, long number, long[][] bids, long[][] asks) {
        if (number < channelOf.get(symbol).lastMissing()) {
            return false;
        }
        boolean used = books.get(symbol).onSnapshot(number, bids, asks);
        show(symbol);
        return used;
    }

    // Requests from screens

    boolean watch(String screen, String symbol) {
        return screens.watch(screen, symbol, books.get(symbol).quote());
    }

    boolean unwatch(String screen, String symbol) {
        return screens.unwatch(screen, symbol);
    }

    List<String> poll(String screen, int count) {
        return screens.take(screen, count).stream().map(Quote::toString).toList();
    }

    String quote(String symbol) {
        return books.get(symbol).quote().toString();
    }

    private void show(String symbol) {
        screens.show(symbol, books.get(symbol).quote());
    }
}
