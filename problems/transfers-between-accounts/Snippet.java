/** Each account has its own number, which never changes. */
class Account {
    final long number;
    private long cents;

    Account(long number, long cents) {
        this.number = number;
        this.cents = cents;
    }

    synchronized boolean take(long amount) {
        if (cents < amount) return false;
        cents -= amount;
        return true;
    }

    synchronized void add(long amount) {
        cents += amount;
    }
}

interface TransferLog {
    void moved(long from, long to, long amount);
}

class Transfers {
    private final TransferLog log;

    Transfers(TransferLog log) {
        this.log = log;
    }

    /** Returns false if there is not enough money. */
    boolean move(Account from, Account to, long amount) {
        synchronized (from) {
            synchronized (to) {
                if (!from.take(amount)) return false;
                to.add(amount);
                log.moved(from.number, to.number, amount);
                return true;
            }
        }
    }
}
