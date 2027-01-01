import java.util.Collection;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** The open margin calls, in the order they were opened. */
class Calls {
    private final long extra;
    private final Journal journal;
    private final Set<Account> open = new LinkedHashSet<>();

    Calls(long extra, Journal journal) {
        this.extra = extra;
        this.journal = journal;
    }

    long target(Account account) {
        long need = account.need();
        return need + (need * extra + 99) / 100;
    }

    /** Opens and ends the margin calls of these clients, where it is time to. */
    void review(Collection<Account> accounts) {
        accounts.stream().filter(this::isDue).sorted(Comparator.comparingInt(account -> account.number)).forEach(this::turn);
    }

    private boolean isDue(Account account) {
        return open.contains(account) ? account.worth() >= target(account) : account.worth() < account.need();
    }

    private void turn(Account account) {
        if (open.remove(account)) {
            journal.write("MET " + account.client);
        } else {
            open.add(account);
            journal.write("CALL " + text(account));
        }
    }

    /** What the client still has to send, or 0 without an open call. */
    long amount(Account account) {
        return open.contains(account) ? target(account) - account.worth() : 0;
    }

    List<String> first(int count) {
        return open.stream().limit(count).map(this::text).toList();
    }

    private String text(Account account) {
        return account.client + " " + amount(account);
    }
}
