// stage: 1
import java.util.*;

/** Lets each client make a number of calls per second, and short bursts on top of that. */
class CallLimiter {
    private static final long CALL = 1000;  // one call, in thousandths

    private static final class Client {
        long left;   // what this client may still use, in thousandths of a call
        long since;  // the time in ms at which left was brought up to date

        Client(long left, long since) {
            this.left = left;
            this.since = since;
        }
    }

    private final long perSecond;  // also the thousandths of a call added in each ms
    private final long burst;
    private final Map<String, Client> clients = new HashMap<>();

    CallLimiter(long perSecond, long burst) {
        this.perSecond = perSecond;
        this.burst = burst * CALL;
    }

    boolean allow(String name, long now) {
        Client client = clients.computeIfAbsent(name, n -> new Client(burst, now));
        refresh(client, now);
        if (client.left < CALL) return false;
        client.left -= CALL;
        return true;
    }

    /** How long this client has to wait until a call is allowed. */
    long waitMs(String name, long now) {
        Client client = clients.get(name);
        if (client == null) return 0;
        refresh(client, now);
        long missing = CALL - client.left;
        return missing <= 0 ? 0 : (missing + perSecond - 1) / perSecond;  // rounded up
    }

    /** Forgets clients with a full allowance, and returns how many are left. */
    int tidy(long now) {
        clients.values().removeIf(client -> {
            refresh(client, now);
            return client.left == burst;
        });
        return clients.size();
    }

    private void refresh(Client client, long now) {
        int passed = (int) (now - client.since);
        client.left = Math.min(burst, client.left + passed * perSecond);
        client.since = now;
    }
}
