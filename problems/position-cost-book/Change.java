import java.util.*;
import java.util.function.LongSupplier;

class ServiceDown extends RuntimeException {}

interface ReferenceService {
    Instrument load(String symbol);
}

record Instrument(long lotSize) {}

class Entry {
    final Instrument instrument;
    long usedAt;

    Entry(Instrument instrument, long usedAt) {
        this.instrument = instrument;
        this.usedAt = usedAt;
    }
}

class InstrumentCache {
    private static final long MAX_AGE_MS = 60_000;
    private final ReferenceService service;
    private final LongSupplier clock;
    private final Map<String, Entry> entries = new HashMap<>();

    InstrumentCache(ReferenceService service, LongSupplier clock) {
        this.service = service;
        this.clock = clock;
    }

    synchronized Instrument get(String symbol) {
        long now = clock.getAsLong();
        Entry entry = entries.get(symbol);
        if (entry != null) {
            if (now - entry.usedAt < MAX_AGE_MS) {
                entry.usedAt = now;
                return entry.instrument;
            }
            entries.remove(symbol);
        }
        Instrument instrument = service.load(symbol);
        if (instrument != null) {
            entries.put(symbol, new Entry(instrument, now));
        }
        return instrument;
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
