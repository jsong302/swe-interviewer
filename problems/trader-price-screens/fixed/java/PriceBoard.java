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
        Message message = new LevelUpdate(number, LevelUpdate.Side.valueOf(side), price, size);
        receive(channels.get(channelName), message, List.of(symbol));
    }

    void clear(String channelName, long number) {
        Channel channel = channels.get(channelName);
        receive(channel, new Message.Clear(number), channel.symbols());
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

    /** Handles the next message of a channel. It is about these symbols. */
    private void receive(Channel channel, Message message, List<String> symbols) {
        Channel.Arrival arrival = channel.arrive(message.number());
        if (arrival == Channel.Arrival.OLD) {
            return;
        }
        List<String> changed = symbols;
        if (arrival == Channel.Arrival.AFTER_GAP) {
            changed = channel.symbols();  // the missing message can have been about any of them
            changed.forEach(symbol -> books.get(symbol).onGap());
        }
        symbols.forEach(symbol -> books.get(symbol).onMessage(message));
        changed.forEach(this::show);
    }

    private void show(String symbol) {
        screens.show(symbol, books.get(symbol).quote());
    }
}
