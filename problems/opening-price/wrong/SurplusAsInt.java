// stage: 1
import java.util.*;

class OpeningPrice {
    private static final int WANTED = 0, OFFERED = 1;

    static long[] opening(int[][] buys, int[][] sells, int last) {
        TreeMap<Integer, long[]> changes = new TreeMap<>(); // price -> change in shares wanted and offered
        long wanted = 0, offered = 0;
        for (int[] buy : buys) {
            wanted += buy[1];
            // One tick above its limit, a buyer drops out.
            changes.computeIfAbsent(buy[0] + 1, price -> new long[2])[WANTED] -= buy[1];
        }
        for (int[] sell : sells) {
            changes.computeIfAbsent(sell[0], price -> new long[2])[OFFERED] += sell[1];
        }

        long bestPrice = 0, bestVolume = 0, bestSurplus = 0;
        int low = 0; // the first price of the current range
        for (Map.Entry<Integer, long[]> next : changes.entrySet()) {
            // Every price from `low` up to `high` gives the same trade, so take the one closest to `last`.
            int high = next.getKey() - 1;
            long price = Math.min(Math.max(last, low), high);
            long volume = Math.min(wanted, offered);
            long surplus = Math.abs((int) (wanted - offered));
            boolean better = volume > bestVolume
                    || volume == bestVolume && surplus < bestSurplus
                    || volume == bestVolume && surplus == bestSurplus && Math.abs(price - last) < Math.abs(bestPrice - last);
            if (volume > 0 && better) {
                bestPrice = price;
                bestVolume = volume;
                bestSurplus = surplus;
            }
            low = next.getKey();
            wanted += next.getValue()[WANTED];
            offered += next.getValue()[OFFERED];
        }
        return new long[] {bestPrice, bestVolume}; // above the last change nobody buys
    }
}
