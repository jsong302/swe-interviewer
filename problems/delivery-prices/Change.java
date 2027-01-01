import java.util.*;

class StoreDown extends RuntimeException {}

record Notice(String id, String order, long cents) {}

class PaymentNotices {
    private final Store store;
    private final Mailer mailer;
    private final Set<String> known = new HashSet<>();

    PaymentNotices(Store store, Mailer mailer) {
        this.store = store;
        this.mailer = mailer;
    }

    int handle(Notice notice) {
        if (!known.add(notice.id())) return 200;
        if (!store.hasOrder(notice.order())) {
            Log.warn("notice " + notice.id() + ": no order " + notice.order());
            return 200;
        }
        store.addPayment(notice.order(), notice.cents());
        String receipt = "Order " + notice.order() + ": we received " + notice.cents() + " cents.";
        mailer.send(store.email(notice.order()), receipt);
        return 200;
    }
}

class Log {
    static void warn(String text) {}
}

class Store {
    boolean down;
    final Map<String, Long> paid = new HashMap<>();  // order -> cents

    boolean hasOrder(String order) {
        check();
        return paid.containsKey(order);
    }

    void addPayment(String order, long cents) {
        check();
        paid.merge(order, cents, Long::sum);
    }

    String email(String order) {
        check();
        return order + "@shop.example";
    }

    private void check() {
        if (down) throw new StoreDown();
    }
}

class Mailer {
    void send(String address, String text) {}
}

class Harness {
    private final Store store = new Store();
    private final List<PaymentNotices> copies = new ArrayList<>();

    Harness(int copies) {
        for (int i = 0; i < copies; i++) this.copies.add(new PaymentNotices(store, new Mailer()));
    }

    void order(String id) { store.paid.put(id, 0L); }

    void storeDown(boolean down) { store.down = down; }

    /** Whether the card company takes the notice as delivered. */
    boolean notice(int copy, String id, String order, long cents) {
        try {
            return copies.get(copy).handle(new Notice(id, order, cents)) == 200;
        } catch (StoreDown e) {
            return false;
        }
    }

    long paid(String order) { return store.paid.get(order); }
}
