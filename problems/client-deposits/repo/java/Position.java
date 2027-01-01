import java.util.HashMap;
import java.util.Map;

/** What one client holds in the contracts of one product. */
class Position {
    private final Product product;
    private final Map<Contract, Long> lots = new HashMap<>();
    /** For everything bought, less what was received for everything sold. */
    private long paid;

    Position(Product product) {
        this.product = product;
    }

    void trade(Contract contract, long traded, long price) {
        long held = lots.getOrDefault(contract, 0L) + traded;
        if (held == 0) {
            lots.remove(contract);
        } else {
            lots.put(contract, held);
        }
        paid += traded * price;
    }

    boolean isEmpty() {
        return lots.isEmpty();
    }

    /** What the client has gained, or lost if it is below zero, at the latest prices. */
    long result() {
        long value = 0;
        for (Map.Entry<Contract, Long> held : lots.entrySet()) {
            value += held.getValue() * held.getKey().price();
        }
        return value - paid;
    }

    long need() {
        long bought = 0;
        long sold = 0;
        for (long held : lots.values()) {
            if (held > 0) {
                bought += held;
            } else {
                sold -= held;
            }
        }
        return product.need(bought, sold);
    }
}
