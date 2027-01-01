import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** The open margin calls, in the order they were opened. */
class Calls {
    private final long extra;
    private final Journal journal;
    private final Map<Account, Long> targets = new LinkedHashMap<>();

    Calls(long extra, Journal journal) {
        this.extra = extra;
        this.journal = journal;
    }

    long target(Account account) {
        long need = account.need();
        return need + (need * extra + 99) / 100;
    }

    /** Opens or ends the margin call of a client, if it is time to. */
    void review(Account account) {
        Long target = targets.get(account);
        if (target != null) {
            if (account.worth() >= target) {
                targets.remove(account);
                journal.write("MET " + account.client);
            }
        } else if (account.worth() < account.need()) {
            targets.put(account, target(account));
            journal.write("CALL " + text(account));
        }
    }

    /** What the client still has to send, or 0 without an open call. */
    long amount(Account account) {
        Long target = targets.get(account);
        return target == null ? 0 : target - account.worth();
    }

    List<String> first(int count) {
        return targets.keySet().stream().limit(count).map(this::text).toList();
    }

    private String text(Account account) {
        return account.client + " " + amount(account);
    }
}
