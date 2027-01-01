import java.util.HashMap;
import java.util.Map;

/** One contract, its latest price and who holds it. */
class Contract {
    final Product product;
    private long price;
    private boolean expired;
    /** The lots of each client who has any. */
    private final Map<Account, Long> holders = new HashMap<>();

    Contract(Product product, long price) {
        this.product = product;
        this.price = price;
    }

    long price() {
        return price;
    }

    boolean isExpired() {
        return expired;
    }

    void expire() {
        expired = true;
    }

    Map<Account, Long> holders() {
        return holders;
    }

    long lotsOf(Account account) {
        return holders.getOrDefault(account, 0L);
    }

    void hold(Account account, long lots) {
        if (lots == 0) {
            holders.remove(account);
        } else {
            holders.put(account, lots);
        }
    }

    void moveTo(long price) {
        this.price = price;
    }
}
