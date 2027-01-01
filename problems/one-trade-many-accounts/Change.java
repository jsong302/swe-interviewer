import java.util.*;
import java.util.stream.IntStream;

class DbException extends RuntimeException {
    DbException(String message) { super(message); }
}

class BankException extends RuntimeException {
    BankException(String message) { super(message); }
}

record Trade(String id, long qty, long time) {}

record AccountSize(String account, long size) {}

record Share(String account, long units) {}

interface Db {
    List<AccountSize> accountSizes();

    List<AccountSize> accountSizesAt(long time);

    List<Share> shares(String tradeId);

    void deleteShares(String tradeId);

    void insertShare(String tradeId, Share share);

    void inTransaction(Runnable work);
}

interface Bank {
    void send(String tradeId, List<Share> shares);
}

final class Splitter {
    private Splitter() {}

    /** Shares out qty units by size. Units left over go one by one to the largest remainders. */
    static List<Share> split(long qty, List<AccountSize> sizes) {
        long total = sizes.stream().mapToLong(AccountSize::size).sum();
        long[] units = sizes.stream().mapToLong(s -> qty * s.size() / total).toArray();
        IntStream.range(0, units.length).boxed()
                .sorted(Comparator.comparingLong((Integer i) -> qty * sizes.get(i).size() % total).reversed())
                .limit(qty - Arrays.stream(units).sum())
                .forEach(i -> units[i]++);
        return IntStream.range(0, units.length).mapToObj(i -> new Share(sizes.get(i).account(), units[i])).toList();
    }
}

class SplitJob {
    private static final System.Logger LOG = System.getLogger("split");
    private final Db db;
    private final Bank bank;

    SplitJob(Db db, Bank bank) {
        this.db = db;
        this.bank = bank;
    }

    void run(Trade trade) {
        List<Share> saved = db.shares(trade.id());
        if (!saved.isEmpty() && saved.stream().mapToLong(Share::units).sum() == trade.qty()) {
            LOG.log(System.Logger.Level.DEBUG, "trade {0} is already split", trade.id());
            return;
        }
        List<Share> shares = Splitter.split(trade.qty(), db.accountSizes());
        db.deleteShares(trade.id());
        for (Share share : shares) {
            db.insertShare(trade.id(), share);
        }
        bank.send(trade.id(), shares);
    }
}

/** Only drives the job with a pretend database and bank. */
class SplitScript implements Db, Bank {
    private final List<String> accounts;
    private final TreeMap<Long, Map<String, Long>> sizes = new TreeMap<>();  // from when -> account -> size
    private final Map<String, Long> times = new HashMap<>();
    private final Map<String, List<Long>> first = new HashMap<>();  // what was saved the first time
    private final Map<String, List<Share>> known = new HashMap<>();
    private Map<String, List<Share>> rows = new HashMap<>();
    private long now;
    private boolean turned;
    private int insertsLeft = Integer.MAX_VALUE;
    private int bankFailures;
    private final SplitJob job = new SplitJob(this, this);

    SplitScript(List<String> accounts, List<Long> first) {
        this.accounts = accounts;
        Map<String, Long> start = new LinkedHashMap<>();
        for (int i = 0; i < accounts.size(); i++) start.put(accounts.get(i), first.get(i));
        sizes.put(0L, start);
    }

    private List<AccountSize> listed(Map<String, Long> from) {
        List<AccountSize> out = new ArrayList<>();
        from.forEach((account, size) -> out.add(new AccountSize(account, size)));
        if (turned) Collections.reverse(out);
        return out;
    }

    public List<AccountSize> accountSizes() { return listed(sizes.lastEntry().getValue()); }

    public List<AccountSize> accountSizesAt(long time) { return listed(sizes.floorEntry(time).getValue()); }

    public List<Share> shares(String tradeId) { return List.copyOf(rows.getOrDefault(tradeId, List.of())); }

    public void deleteShares(String tradeId) { rows.remove(tradeId); }

    public void insertShare(String tradeId, Share share) {
        if (insertsLeft == 0) {
            insertsLeft = Integer.MAX_VALUE;
            throw new DbException("connection lost");
        }
        insertsLeft--;
        rows.computeIfAbsent(tradeId, t -> new ArrayList<>()).add(share);
    }

    public void inTransaction(Runnable work) {
        Map<String, List<Share>> before = new HashMap<>();
        rows.forEach((tradeId, shares) -> before.put(tradeId, new ArrayList<>(shares)));
        try {
            work.run();
        } catch (DbException e) {
            rows = before;
            throw e;
        }
    }

    public void send(String tradeId, List<Share> shares) {
        if (bankFailures > 0) {
            bankFailures--;
            throw new BankException("no answer");
        }
        known.put(tradeId, List.copyOf(shares));
    }

    String run(String tradeId, long qty) {
        now++;
        times.putIfAbsent(tradeId, now);
        try {
            job.run(new Trade(tradeId, qty, times.get(tradeId)));
            first.putIfAbsent(tradeId + " " + qty, saved(tradeId));
            return "ok";
        } catch (DbException | BankException e) {
            return "failed";
        }
    }

    void resize(String account, long size) {
        now++;
        Map<String, Long> next = new LinkedHashMap<>(sizes.lastEntry().getValue());
        next.put(account, size);
        sizes.put(now, next);
    }

    void turnRows() { turned = !turned; }

    void loseDbAfter(int inserts) { insertsLeft = inserts; }

    void loseBank(int count) { bankFailures = count; }

    List<Long> saved(String tradeId) { return units(shares(tradeId)); }

    boolean sameAsFirst(String tradeId, long qty) { return saved(tradeId).equals(first.get(tradeId + " " + qty)); }

    List<Long> atBank(String tradeId) { return units(known.getOrDefault(tradeId, List.of())); }

    private List<Long> units(List<Share> shares) {
        return shares.stream().sorted(Comparator.comparingInt(s -> accounts.indexOf(s.account()))).map(Share::units).toList();
    }
}
