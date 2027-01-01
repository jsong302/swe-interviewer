import java.util.HashMap;
import java.util.Map;

/** The money and the positions of one client. */
class Account {
    final String client;
    private final Map<Product, Position> positions = new HashMap<>();
    private long cash;

    Account(String client) {
        this.client = client;
    }

    /** Money in, or out if the amount is below zero. */
    void pay(long amount) {
        cash += amount;
    }

    void trade(Contract contract, long lots, long price) {
        Position position = positions.computeIfAbsent(contract.product, Position::new);
        position.trade(contract, lots, price);
        if (position.isEmpty()) {
            positions.remove(contract.product);
        }
    }

    long worth() {
        return cash + positions.values().stream().mapToLong(Position::result).sum();
    }

    long need() {
        return positions.values().stream().mapToLong(Position::need).sum();
    }
}
