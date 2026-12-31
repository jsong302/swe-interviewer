import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.LongSupplier;

class ServiceDown extends RuntimeException {}

interface ReferenceService {
    Instrument load(String symbol);
}

record Instrument(long lotSize) {}

/** A null instrument means that the service does not know the symbol. */
record Entry(Instrument instrument, long reloadAt) {}

class InstrumentCache {
    private static final long MAX_AGE_MS = 60_000;
    private static final long RETRY_MS = 1_000;
    private final ReferenceService service;
    private final LongSupplier clock;
    private final Map<String, Entry> entries = new ConcurrentHashMap<>();
    private final Map<String, Object> loading = new ConcurrentHashMap<>();

    InstrumentCache(ReferenceService service, LongSupplier clock) {
        this.service = service;
        this.clock = clock;
    }

    Instrument get(String symbol) {
        Entry entry = entries.get(symbol);
        if (isFresh(entry)) {
            return entry.instrument();
        }
        synchronized (loading.computeIfAbsent(symbol, s -> new Object())) {
            entry = entries.get(symbol); // another thread may have just loaded it
            return isFresh(entry) ? entry.instrument() : load(symbol, entry);
        }
    }

    private boolean isFresh(Entry entry) {
        return entry != null && clock.getAsLong() < entry.reloadAt();
    }

    private Instrument load(String symbol, Entry last) {
        long now = clock.getAsLong();
        Entry entry;
        try {
            entry = new Entry(service.load(symbol), now + MAX_AGE_MS);
        } catch (ServiceDown e) {
            if (last == null) {
                throw e;
            }
            entry = new Entry(last.instrument(), now + RETRY_MS);
        }
        entries.put(symbol, entry);
        return entry.instrument();
    }
}

/** Only drives the cache with a pretend service and clock. */
class CacheScript {
    private final Map<String, Instrument> published = new HashMap<>();
    private boolean down;
    private long now;
    private int calls;
    private final InstrumentCache cache = new InstrumentCache(this::load, () -> now);

    private Instrument load(String symbol) {
        calls++;
        if (down) throw new ServiceDown();
        return published.get(symbol);
    }

    void publish(String symbol, long lot) { published.put(symbol, new Instrument(lot)); }

    void setDown(boolean down) { this.down = down; }

    void setTime(long now) { this.now = now; }

    Object get(String symbol) {
        try {
            Instrument found = cache.get(symbol);
            return found == null ? null : found.lotSize();
        } catch (ServiceDown e) {
            return "service down";
        }
    }

    int serviceCalls() { return calls; }
}
