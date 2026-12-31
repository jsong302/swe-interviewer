import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Knows what every screen is watching, and what it still has to be sent. */
class Screens {
    private static class Screen {
        final List<String> watching = new ArrayList<>();
        final List<String> waiting = new ArrayList<>();
    }

    private final Map<String, Screen> screens = new HashMap<>();
    private final Map<String, Quote> latest = new HashMap<>();
    private final Map<String, Quote> sent = new HashMap<>();

    boolean watch(String name, String symbol, Quote quote) {
        Screen screen = screen(name);
        if (screen.watching.contains(symbol)) {
            return false;
        }
        screen.watching.add(symbol);
        screen.waiting.add(symbol);
        latest.put(symbol, quote);
        return true;
    }

    boolean unwatch(String name, String symbol) {
        Screen screen = screen(name);
        screen.waiting.remove(symbol);
        return screen.watching.remove(symbol);
    }

    /** The quote of this symbol may have changed. */
    void show(String symbol, Quote quote) {
        latest.put(symbol, quote);
        for (Screen screen : screens.values()) {
            if (!screen.watching.contains(symbol)) {
                continue;
            }
            if (quote.equals(sent.get(symbol))) {
                screen.waiting.remove(symbol);
            } else if (!screen.waiting.contains(symbol)) {
                screen.waiting.add(symbol);
            }
        }
    }

    /** The next quotes to send to this screen. */
    List<Quote> take(String name, int count) {
        List<String> waiting = screen(name).waiting;
        List<String> next = waiting.subList(0, Math.min(count, waiting.size()));
        List<Quote> quotes = next.stream().map(latest::get).toList();
        next.clear();
        quotes.forEach(quote -> sent.put(quote.symbol(), quote));
        return quotes;
    }

    private Screen screen(String name) {
        return screens.computeIfAbsent(name, n -> new Screen());
    }
}
