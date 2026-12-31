import java.util.*;
import java.util.concurrent.ThreadLocalRandom;

class GatewayException extends Exception {}

class RefusedException extends GatewayException {}

class BusyException extends GatewayException {}

class NoReplyException extends GatewayException {}

record Order(long goodUntil) {}

interface Gateway {
    void send(long id, Order order) throws GatewayException;
}

interface Clock {
    long now();

    void sleep(long ms);
}

enum Status { ACCEPTED, REJECTED, UNKNOWN }

class OrderSender {
    private static final System.Logger LOG = System.getLogger("orders");
    private static final int MAX_ATTEMPTS = 4;
    private final Gateway gateway;
    private final Clock clock;
    private long lastId;

    OrderSender(Gateway gateway, Clock clock) {
        this.gateway = gateway;
        this.clock = clock;
    }

    Status submit(Order order) {
        long id = newId(); // one id for all attempts, so the venue can drop repeats
        boolean mayBeLive = false;
        long delayMs = 10;
        for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
            if (attempt > 1) {
                clock.sleep(ThreadLocalRandom.current().nextLong(delayMs / 2, delayMs * 3 / 2 + 1));
                delayMs *= 2;
            }
            if (clock.now() >= order.goodUntil()) {
                break;
            }
            try {
                gateway.send(id, order);
                return Status.ACCEPTED;
            } catch (RefusedException e) {
                return Status.REJECTED;
            } catch (GatewayException e) {
                LOG.log(System.Logger.Level.WARNING, "send failed, attempt " + attempt, e);
                mayBeLive |= e instanceof NoReplyException;
            }
        }
        return mayBeLive ? Status.UNKNOWN : Status.REJECTED;
    }

    private long newId() {
        return ++lastId;
    }
}

/** Only drives the sender with a pretend gateway and clock. The last answer repeats. */
class SubmitScript implements Gateway, Clock {
    private final List<String> answers;
    private final long goodUntil;
    private final Set<Long> live = new HashSet<>();
    private final OrderSender sender = new OrderSender(this, this);
    private long time;
    private int messages;
    private int late;

    SubmitScript(List<String> answers, long goodUntil) {
        this.answers = answers;
        this.goodUntil = goodUntil;
    }

    public long now() { return time; }

    public void sleep(long ms) { time += ms; }

    public void send(long id, Order order) throws GatewayException {
        String answer = answers.get(Math.min(messages, answers.size() - 1));
        messages++;
        if (time >= order.goodUntil()) late++;
        if (answer.equals("busy")) throw new BusyException();
        if (answer.equals("lost on the way")) { sleep(50); throw new NoReplyException(); }
        if (!live.contains(id) && answer.equals("refused")) throw new RefusedException();
        live.add(id);
        if (answer.equals("live but reply lost")) { sleep(50); throw new NoReplyException(); }
    }

    String submit() { return sender.submit(new Order(goodUntil)).name(); }

    int liveOrders() { return live.size(); }

    int messagesSent() { return messages; }

    int sentTooLate() { return late; }
}
