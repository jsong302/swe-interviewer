import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Knows what clients have, what they need, and who is short of money. */
class MarginDesk {
    private final Map<String, Product> products = new HashMap<>();
    private final Map<String, Contract> contracts = new HashMap<>();
    private final Map<String, Account> accounts = new HashMap<>();
    private final Journal journal = new Journal();
    private final Calls calls;
    private final long extra;

    MarginDesk(int extra) {
        this.extra = extra;
        calls = new Calls(journal);
    }

    boolean addProduct(String product, long rate, long spread) {
        return products.putIfAbsent(product, new Product(rate, spread)) == null;
    }

    boolean addContract(String contract, String product, long price) {
        Product found = products.get(product);
        return found != null && contracts.putIfAbsent(contract, new Contract(found, price)) == null;
    }

    boolean addClient(String client) {
        return accounts.putIfAbsent(client, new Account(client, accounts.size())) == null;
    }

    boolean deposit(String client, long amount) {
        Account account = accounts.get(client);
        if (account == null) {
            return false;
        }
        account.pay(amount);
        calls.review(List.of(account));
        return true;
    }

    boolean withdraw(String client, long amount) {
        Account account = accounts.get(client);
        if (account == null || account.worth() - amount < account.target()) {
            return false;
        }
        account.pay(-amount);
        return true;
    }

    boolean trade(String client, String contract, long lots, long price) {
        Account account = accounts.get(client);
        Contract traded = live(contract);
        if (account == null || traded == null) {
            return false;
        }
        account.trade(traded, lots, price, extra);
        calls.review(List.of(account));
        return true;
    }

    boolean price(String contract, long price) {
        Contract found = live(contract);
        if (found == null) {
            return false;
        }
        found.moveTo(price);
        calls.review(found.holders().keySet());
        return true;
    }

    boolean expire(String contract, long price) {
        Contract found = live(contract);
        if (found == null) {
            return false;
        }
        found.moveTo(price);
        List<Account> holders = List.copyOf(found.holders().keySet());
        for (Account account : holders) {
            account.trade(found, -found.lotsOf(account), price, extra);
        }
        found.expire();
        calls.review(holders);
        return true;
    }

    /** Worth, need, and the amount of the margin call. */
    long[] status(String client) {
        Account account = accounts.get(client);
        if (account == null) {
            return new long[3];
        }
        return new long[] {account.worth(), account.need(), calls.amount(account)};
    }

    List<String> openCalls(int count) {
        return calls.first(count);
    }

    List<String> journal(int since) {
        return journal.since(since);
    }

    /** The contract, or null if it is unknown or can no longer be traded. */
    private Contract live(String contract) {
        Contract found = contracts.get(contract);
        return found == null || found.isExpired() ? null : found;
    }
}
