import java.util.HashMap;
import java.util.Map;

/** The money and the positions of one client. The need is always up to date. */
class Account {
    final String client;
    /** In the order added. */
    final int number;
    private final Map<Product, Position> positions = new HashMap<>();
    private final Map<Contract, Long> lotsHeld = new HashMap<>();
    private long cash;
    private long need;

    Account(String client, int number) {
        this.client = client;
        this.number = number;
    }

    /** Money in, or out if the amount is below zero. */
    void pay(long amount) {
        cash += amount;
    }

    void trade(Contract contract, long lots, long price) {
        Position position = positions.computeIfAbsent(contract.product, Position::new);
        long before = contract.lotsOf(this);
        need -= position.need();
        position.change(before, before + lots);
        need += position.need();
        contract.hold(this, before + lots);
        if (before + lots == 0) {
            lotsHeld.remove(contract);
        } else {
            lotsHeld.put(contract, before + lots);
        }
        cash -= lots * price;
    }

    long worth() {
        long worth = cash;
        for (Map.Entry<Contract, Long> held : lotsHeld.entrySet()) {
            worth += held.getValue() * held.getKey().price();
        }
        return worth;
    }

    long need() {
        return need;
    }
}
