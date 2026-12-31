// stage: 1
import java.util.*;

/** Open orders, kept in arrays made once at the start of the day. */
class OrderTable {
    private final String[] symbols;
    private final String[] ids;
    private final long[] qty;  // shares still open, 0 when the row is not in use
    private final long[] price;
    private final Deque<Integer> free = new ArrayDeque<>();
    private final Map<String, Integer> rowOf = new HashMap<>();         // order id -> row
    private final Map<String, List<Integer>> rowsOf = new HashMap<>();  // symbol -> rows, oldest order first

    OrderTable(int capacity) {
        symbols = new String[capacity];
        ids = new String[capacity];
        qty = new long[capacity];
        price = new long[capacity];
        for (int row = 0; row < capacity; row++) free.addLast(row);
    }

    boolean add(String id, String symbol, long shares, long cents) {
        if (rowOf.containsKey(id) || free.isEmpty()) return false;
        int row = free.pop();
        symbols[row] = symbol;
        ids[row] = id;
        qty[row] = shares;
        price[row] = cents;
        rowOf.put(id, row);
        rowsOf.computeIfAbsent(symbol, s -> new ArrayList<>()).add(row);
        return true;
    }

    long fill(String id, long shares) {
        Integer row = rowOf.get(id);
        if (row == null) return -1;
        long left = Math.max(0, qty[row] - shares);
        qty[row] = left;
        if (left == 0) close(id);
        return left;
    }

    boolean cancel(String id) {
        if (!rowOf.containsKey(id)) return false;
        rowsOf.get(symbolOf(id)).remove(rowOf.get(id));
        close(id);
        return true;
    }

    String symbolOf(String id) {
        Integer row = rowOf.get(id);
        return row == null ? null : symbols[row];
    }

    long exposure(String symbol) {
        long total = 0;
        for (int row : openRows(symbol)) total += qty[row] * price[row];
        return total;
    }

    List<String> orders(String symbol) {
        List<String> out = new ArrayList<>();
        for (int row : openRows(symbol)) out.add(ids[row]);
        return out;
    }

    private void close(String id) {
        int row = rowOf.remove(id);
        qty[row] = 0;
        free.push(row);
    }

    /** Drops the rows of finished orders, then returns what is left. */
    private List<Integer> openRows(String symbol) {
        List<Integer> rows = rowsOf.getOrDefault(symbol, new ArrayList<>());
        rows.removeIf(row -> qty[row] == 0);
        return rows;
    }
}
