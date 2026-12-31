// stage: 3
import java.util.*;

class PriceHistory {
    /** What we keep about a run of consecutive trades. */
    private record Block(long high, long low, long fall) {
        // Far outside any price, and small enough that high - low cannot overflow.
        static final Block NOTHING = new Block(Long.MIN_VALUE / 4, Long.MAX_VALUE / 4, 0);

        static Block of(long price) { return new Block(price, price, 0); }

        Block then(Block later) {
            return new Block(
                    Math.max(high, later.high),
                    Math.min(low, later.low),
                    Math.max(Math.max(fall, later.fall), high - later.low));
        }
    }

    private final List<Integer> seconds = new ArrayList<>(); // of each trade, never decreasing
    private final Map<Long, Integer> place = new HashMap<>(); // trade id -> position in arrival order
    // levels.get(k).get(i) sums up the 2^k trades from i * 2^k on. Only full blocks are stored.
    private final List<List<Block>> levels = new ArrayList<>(List.of(new ArrayList<>()));

    void onTrade(long id, int second, long price) {
        place.put(id, seconds.size());
        seconds.add(second);
        Block block = Block.of(price);
        for (int k = 0; ; k++) {
            if (k == levels.size()) levels.add(new ArrayList<>());
            List<Block> level = levels.get(k);
            level.add(block);
            int size = level.size();
            if (size % 2 == 1) return;
            block = level.get(size - 2).then(level.get(size - 1));
        }
    }

    long worstFall(int start, int end) {
        int left = tradesBefore(start);
        int right = tradesBefore(end + 1);
        Block before = Block.NOTHING;
        Block after = Block.NOTHING;
        // Take blocks from both ends of [left, right), moving to larger blocks each time.
        for (int k = 0; left < right; k++) {
            List<Block> level = levels.get(k);
            if (left % 2 == 1) before = before.then(level.get(left++));
            if (right % 2 == 1) after = level.get(--right).then(after);
            left /= 2;
            right /= 2;
        }
        return before.then(after).fall();
    }

    boolean correct(long id, long price) {
        Integer i = place.get(id);
        if (i == null) return false;
        replace(i, Block.of(price));
        return true;
    }

    boolean cancel(long id) {
        Integer i = place.remove(id);
        if (i == null) return false;
        replace(i, i == 0 ? Block.NOTHING : levels.get(0).get(i - 1));
        return true;
    }

    private void replace(int i, Block block) {
        levels.get(0).set(i, block);
        for (int k = 1; k < levels.size(); k++) {
            i /= 2;
            if (i >= levels.get(k).size()) return;
            List<Block> below = levels.get(k - 1);
            levels.get(k).set(i, below.get(2 * i).then(below.get(2 * i + 1)));
        }
    }

    /** How many trades happened before the given second. */
    private int tradesBefore(int second) {
        int low = 0;
        int high = seconds.size();
        while (low < high) {
            int middle = (low + high) >>> 1;
            if (seconds.get(middle) < second) low = middle + 1;
            else high = middle;
        }
        return low;
    }
}
