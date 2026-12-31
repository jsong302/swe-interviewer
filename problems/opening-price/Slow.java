// stage: 1
// Adds up all orders again for every price that could matter.
import java.util.*;

class OpeningPrice {
    static long[] opening(int[][] buys, int[][] sells, int last) {
        Set<Integer> prices = new HashSet<>(List.of(last));
        for (int[] buy : buys) { prices.add(buy[0]); prices.add(buy[0] + 1); }
        for (int[] sell : sells) { prices.add(sell[0] - 1); prices.add(sell[0]); }
        long bestPrice = 0, bestVolume = 0, bestSurplus = 0;
        for (int price : prices) {
            long wanted = 0, offered = 0;
            for (int[] buy : buys) if (buy[0] >= price) wanted += buy[1];
            for (int[] sell : sells) if (sell[0] <= price) offered += sell[1];
            long volume = Math.min(wanted, offered), surplus = Math.abs(wanted - offered);
            if (volume == 0 || volume < bestVolume) continue;
            if (volume > bestVolume || surplus < bestSurplus
                    || surplus == bestSurplus && Math.abs(price - last) < Math.abs(bestPrice - last)) {
                bestPrice = price;
                bestVolume = volume;
                bestSurplus = surplus;
            }
        }
        return new long[] {bestPrice, bestVolume};
    }
}
