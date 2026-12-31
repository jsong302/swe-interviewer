// stage: 1
import java.util.*;

/** What happened in one symbol since a client was last told about it. */
class Update {
    private final String symbol;
    private long last;
    private long volume;
    private final Map<String, Long> venues = new TreeMap<>();

    Update(String symbol, long price, String venue, long qty) {
        this.symbol = symbol;
        add(price, venue, qty);
    }

    void add(long price, String venue, long qty) {
        last = price;
        volume += qty;
        venues.merge(venue, qty, Long::sum);
    }

    List<Object> row() {
        return List.of(symbol, last, volume, new TreeMap<>(venues));
    }
}

class Client {
    final Set<String> symbols = new HashSet<>();
    final Map<String, Update> waiting = new LinkedHashMap<>(); // in the order they started waiting
}

class TradeFeed {
    private final Map<String, Client> clients = new HashMap<>();

    void subscribe(String name, String symbol) {
        clients.computeIfAbsent(name, n -> new Client()).symbols.add(symbol);
    }

    void unsubscribe(String name, String symbol) {
        Client client = clients.get(name);
        if (client != null) {
            client.symbols.remove(symbol);
            client.waiting.remove(symbol);
        }
    }

    void onTrade(String symbol, long price, String venue, long qty) {
        Update update = new Update(symbol, price, venue, qty);
        Update done = null;
        for (Client client : clients.values()) {
            if (!client.symbols.contains(symbol)) {
                continue;
            }
            Update waiting = client.waiting.get(symbol);
            if (waiting == null) {
                client.waiting.put(symbol, update);
            } else if (waiting != done) {
                waiting.add(price, venue, qty);
                done = waiting;
            }
        }
    }

    List<List<Object>> poll(String name, int limit) {
        List<List<Object>> rows = new ArrayList<>();
        Client client = clients.get(name);
        if (client == null) {
            return rows;
        }
        Iterator<Update> ready = client.waiting.values().iterator();
        while (ready.hasNext() && rows.size() < limit) {
            rows.add(ready.next().row());
            ready.remove();
        }
        return rows;
    }
}
