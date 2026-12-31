import java.util.*;

class TradeFeed {
    private final Log log;
    final Map<String, Long> last = new HashMap<>();    // symbol -> last price in cents
    final Map<String, Long> volume = new HashMap<>();  // symbol -> shares traded
    long bad;
    private String rest = "";

    TradeFeed(Log log) {
        this.log = log;
    }

    void onPiece(String piece) {
        List<String> lines = new ArrayList<>(List.of((rest + piece).split("\n", -1)));
        rest = lines.remove(lines.size() - 1);  // empty when the piece ends with a whole message
        for (String line : lines) {
            try {
                onMessage(line);
            } catch (IllegalArgumentException e) {
                bad++;
                if (bad <= 10 || bad % 10_000 == 0) log.write("bad message " + bad + ": " + e.getMessage());
            }
        }
    }

    void onMessage(String line) {
        String[] f = line.split("\\|", -1);
        if (f.length != 3) throw new IllegalArgumentException(line);
        String[] p = f[1].replaceFirst("^-", "").split("\\.", 2);
        String part = p.length == 1 ? "00" : (p[1] + "00").substring(0, 2);
        long cents = Long.parseLong(p[0]) * 100 + Long.parseLong(part);
        if (f[1].startsWith("-")) cents = -cents;
        long shares = Long.parseLong(f[2]);
        last.put(f[0], cents);
        volume.merge(f[0], shares, Long::sum);
    }
}

class Log {
    void write(String text) {}
}

class Harness {
    private final TradeFeed feed = new TradeFeed(new Log());

    void onPiece(String piece) { feed.onPiece(piece); }

    Long last(String symbol) { return feed.last.get(symbol); }

    long volume(String symbol) { return feed.volume.getOrDefault(symbol, 0L); }

    long bad() { return feed.bad; }
}
