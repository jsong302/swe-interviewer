import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Knows what every screen is watching, and what it still has to be sent. */
class Screens {
    private static class Screen {
        final Set<String> watching = new HashSet<>();
        final Set<String> waiting = new LinkedHashSet<>();  // the longest waiting first
        final Map<String, Quote> sent = new HashMap<>();  // what it shows now
    }

    private final Map<String, Screen> screens = new HashMap<>();
    private final Map<String, Set<Screen>> watchers = new HashMap<>();  // by symbol
    private final Map<String, Quote> latest = new HashMap<>();

    boolean watch(String name, String symbol, Quote quote) {
        Screen screen = screen(name);
        if (!screen.watching.add(symbol)) {
            return false;
        }
        screen.waiting.add(symbol);
        watchers.computeIfAbsent(symbol, s -> new HashSet<>()).add(screen);
        latest.put(symbol, quote);
        return true;
    }

    boolean unwatch(String name, String symbol) {
        Screen screen = screen(name);
        if (!screen.watching.remove(symbol)) {
            return false;
        }
        screen.waiting.remove(symbol);
        screen.sent.remove(symbol);
        watchers.get(symbol).remove(screen);
        return true;
    }

    /** The quote of this symbol may have changed. */
    void show(String symbol, Quote quote) {
        Quote before = latest.put(symbol, quote);
        if (before != null && before.sure() == quote.sure() && samePrice(before.bid(), quote.bid()) && samePrice(before.ask(), quote.ask())) {
            return;
        }
        for (Screen screen : watchers.getOrDefault(symbol, Set.of())) {
            if (quote.equals(screen.sent.get(symbol))) {
                screen.waiting.remove(symbol);
            } else {
                screen.waiting.add(symbol);  // keeps its place if it is waiting already
            }
        }
    }

    private static boolean samePrice(Quote.Level a, Quote.Level b) {
        return a == null || b == null ? a == b : a.price() == b.price();
    }

    /** The next quotes to send to this screen. */
    List<Quote> take(String name, int count) {
        Screen screen = screen(name);
        List<Quote> quotes = new ArrayList<>();
        Iterator<String> next = screen.waiting.iterator();
        while (next.hasNext() && quotes.size() < count) {
            Quote quote = latest.get(next.next());
            next.remove();
            screen.sent.put(quote.symbol(), quote);
            quotes.add(quote);
        }
        return quotes;
    }

    private Screen screen(String name) {
        return screens.computeIfAbsent(name, n -> new Screen());
    }
}
