import java.util.*;

/** The service was not reached, or did not answer. */
class Unavailable extends Exception {}

record Settings(int attempts, long firstWait, int maxFailures, long pause) {}

/** Asks the delivery service for prices. Tries again after a failure, and leaves the service alone while it is down. */
class PriceClient {
    private final DeliveryService service;
    private final Clock clock;
    private final Settings settings;
    private int failures;  // in a row
    private long restUntil;

    PriceClient(DeliveryService service, Clock clock, Settings settings) {
        this.service = service;
        this.clock = clock;
        this.settings = settings;
    }

    /** The price in cents, -1 if the parcel is too heavy, or null if there was no answer. */
    Long price(long grams) {
        long wait = settings.firstWait();
        for (int attempt = 0; attempt < settings.attempts(); attempt++) {
            if (attempt > 0) {
                clock.sleep(wait);
                wait *= 2;
            }
            try {
                return ask(grams);
            } catch (Unavailable e) {
                // The next attempt may do better.
            }
        }
        return null;
    }

    private long ask(long grams) throws Unavailable {
        if (clock.now < restUntil) throw new Unavailable();
        try {
            long answer = service.price(grams);
            failures = 0;
            return answer;
        } catch (Unavailable e) {
            failed();
            throw e;
        }
    }

    private void failed() {
        failures++;
        if (failures >= settings.maxFailures()) restUntil = clock.now + settings.pause();
    }
}

class Clock {
    long now;

    void sleep(long ms) { now += ms; }
}

class DeliveryService {
    private final Clock clock;
    private final long[][] outages;
    final List<Long> asked = new ArrayList<>();

    DeliveryService(Clock clock, long[][] outages) {
        this.clock = clock;
        this.outages = outages;
    }

    long price(long grams) throws Unavailable {
        asked.add(clock.now);
        for (long[] outage : outages) {
            if (outage[0] <= clock.now && clock.now < outage[1]) throw new Unavailable();
        }
        return grams <= 20_000 ? 300 + grams / 10 : -1;
    }
}

/** A test bench: the client with a clock and a service that follow a script. */
class Shop {
    private final Clock clock = new Clock();
    private final DeliveryService service;
    private final PriceClient client;

    Shop(int attempts, long firstWait, int maxFailures, long pause, long[][] outages) {
        service = new DeliveryService(clock, outages);
        client = new PriceClient(service, clock, new Settings(attempts, firstWait, maxFailures, pause));
    }

    Long price(long at, long grams) {
        clock.now = Math.max(clock.now, at);
        return client.price(grams);
    }

    List<Long> asked() { return List.copyOf(service.asked); }
}
