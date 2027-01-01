import java.util.*;

class StoreDown extends RuntimeException {
    StoreDown(String message) { super(message); }
}

interface Store {
    Long get(String key);

    void set(String key, long value);

    /** One step. keepSeconds counts from the moment the key is created. */
    long add(String key, long amount, int keepSeconds, int waitMs);
}

record Account(String id) {}

record Request(String apiKey, String clientName) {}

record Response(int status, String body) {}

interface Service {
    String answer(Account account, Request request);
}

/** At most perMinute calls for each client in one minute of the clock. */
class SharedLimit {
    private static final System.Logger LOG = System.getLogger("limit");
    private final Store store;
    private final long perMinute;

    SharedLimit(Store store, long perMinute) {
        this.store = store;
        this.perMinute = perMinute;
    }

    boolean allow(String client, long now) {
        String key = "calls:" + client + ":" + now / 60_000;
        try {
            return store.add(key, 1, 120, 20) <= perMinute;
        } catch (StoreDown e) {
            LOG.log(System.Logger.Level.DEBUG, "the limit is not checked", e);
            return true;
        }
    }
}

class Api {
    private static final System.Logger LOG = System.getLogger("api");
    private final Map<String, Account> accounts;
    private final SharedLimit limit;
    private final Service service;

    Api(Map<String, Account> accounts, SharedLimit limit, Service service) {
        this.accounts = accounts;
        this.limit = limit;
        this.service = service;
    }

    Response handle(Request request, long now) {
        Account account = accounts.get(request.apiKey());
        if (account == null) return new Response(401, "unknown key");
        if (!limit.allow(account.id(), now)) {
            LOG.log(System.Logger.Level.DEBUG, "refused a call of {0}", account.id());
            return new Response(429, "too many calls");
        }
        return new Response(200, service.answer(account, request));
    }
}

/** Only drives the program with a pretend store. */
class ApiScript implements Store {
    private final Map<String, Long> values = new HashMap<>();
    private final Map<String, Long> ends = new HashMap<>();
    private long now;
    private boolean down;
    private final Api api;

    ApiScript(long perMinute) {
        Map<String, Account> accounts = Map.of("key1", new Account("a1"), "key2", new Account("a2"));
        api = new Api(accounts, new SharedLimit(this, perMinute), (account, request) -> "fine");
    }

    private void check() {
        if (down) throw new StoreDown("no answer");
        ends.entrySet().removeIf(e -> {
            if (e.getValue() > now) return false;
            values.remove(e.getKey());
            return true;
        });
    }

    public Long get(String key) {
        check();
        return values.get(key);
    }

    public void set(String key, long value) {
        check();
        values.put(key, value);
    }

    public long add(String key, long amount, int keepSeconds, int waitMs) {
        check();
        if (!values.containsKey(key)) ends.put(key, now + keepSeconds * 1000L);
        return values.merge(key, amount, Long::sum);
    }

    int call(String apiKey, String clientName, long at) {
        now = at;
        try {
            return api.handle(new Request(apiKey, clientName), at).status();
        } catch (StoreDown e) {
            return 500;
        }
    }

    void storeDown(boolean isDown) { down = isDown; }

    int keysAt(long at) {
        now = at;
        check();
        return values.size();
    }
}
