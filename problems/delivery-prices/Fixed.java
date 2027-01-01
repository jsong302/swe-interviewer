import java.util.*;

class StoreDown extends RuntimeException {}

record Notice(String id, String order, long cents) {}

class PaymentNotices {
    private final Store store;

    PaymentNotices(Store store) {
        this.store = store;
    }

    int handle(Notice notice) {
        if (!store.hasOrder(notice.order())) {
            Log.warn("notice " + notice.id() + ": no order " + notice.order() + " yet");
            return 503;  // the card company sends it again
        }
        String receipt = "Order " + notice.order() + ": we received " + notice.cents() + " cents.";
        store.record(notice, receipt);
        return 200;
    }
}

record Receipt(String order, String text) {}

class Log {
    static void warn(String text) {}
}

class Store {
    boolean down;
    final Map<String, Long> paid = new HashMap<>();           // order -> cents
    private final Set<String> notices = new HashSet<>();      // a table whose key is the id of the notice
    private final List<Receipt> receipts = new ArrayList<>();  // sent by a separate job

    boolean hasOrder(String order) {
        check();
        return paid.containsKey(order);
    }

    /** One transaction: the notice, the payment and the receipt, or nothing if the notice is there already. */
    void record(Notice notice, String receipt) {
        check();
        if (!notices.add(notice.id())) return;
        paid.merge(notice.order(), notice.cents(), Long::sum);
        receipts.add(new Receipt(notice.order(), receipt));
    }

    private void check() {
        if (down) throw new StoreDown();
    }
}

class Harness {
    private final Store store = new Store();
    private final List<PaymentNotices> copies = new ArrayList<>();

    Harness(int copies) {
        for (int i = 0; i < copies; i++) this.copies.add(new PaymentNotices(store));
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
