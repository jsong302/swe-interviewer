import java.util.HashMap;
import java.util.Map;

/** The money and the positions of one client. Worth and need are always up to date. */
class Account {
    final String client;
    /** In the order added. */
    final int number;
    private final Map<Product, Position> positions = new HashMap<>();
    private long worth;
    private long need;
    private long extraMoney;

    Account(String client, int number) {
        this.client = client;
        this.number = number;
    }

    /** Money in, or out if the amount is below zero. */
    void pay(long amount) {
        worth += amount;
    }

    void trade(Contract contract, long lots, long price, long extra) {
        Position position = positions.computeIfAbsent(contract.product, Position::new);
        long before = contract.lotsOf(this);
        need -= position.need();
        extraMoney -= (position.need() * extra + 99) / 100;
        position.change(before, before + lots);
        need += position.need();
        extraMoney += (position.need() * extra + 99) / 100;
        contract.hold(this, before + lots);
        worth += lots * (contract.price() - price);
    }

    long worth() {
        return worth;
    }

    long need() {
        return need;
    }

    long target() {
        return need + extraMoney;
    }
}
