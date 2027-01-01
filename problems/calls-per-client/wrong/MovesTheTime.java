// stage: 1
import java.util.*;

/** Lets each client make a number of calls per second, and short bursts on top of that. */
class CallLimiter {
    private static final class Client {
        long left;   // calls this client may still make
        long since;  // the time in ms at which left was brought up to date

        Client(long left, long since) {
            this.left = left;
            this.since = since;
        }
    }

    private final long perSecond;
    private final long burst;
    private final Map<String, Client> clients = new HashMap<>();

    CallLimiter(long perSecond, long burst) {
        this.perSecond = perSecond;
        this.burst = burst;
    }

    boolean allow(String name, long now) {
        Client client = clients.computeIfAbsent(name, n -> new Client(burst, now));
        refresh(client, now);
        if (client.left < 1) return false;
        client.left--;
        return true;
    }

    /** How long this client has to wait until a call is allowed. */
    long waitMs(String name, long now) {
        Client client = clients.get(name);
        if (client == null) return 0;
        refresh(client, now);
        if (client.left >= 1) return 0;
        long perCall = (1000 + perSecond - 1) / perSecond;  // ms, rounded up
        return client.since + perCall - now;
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
        long added = (now - client.since) * perSecond / 1000;
        if (added > 0 || client.left == burst) {
            client.left = Math.min(burst, client.left + added);
            client.since = client.left == burst ? now : client.since + added * 1000 / perSecond;
        }
    }
}
