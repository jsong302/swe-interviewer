// stage: 1
// Reads the quotes again for every trade.
import java.util.*;

class PriceAtTradeTime {
    static int[] prices(int[][] quotes, int[][] trades, int oldest) {
        int[] answers = new int[trades.length];
        for (int i = 0; i < trades.length; i++) {
            int wanted = trades[i][0], time = trades[i][1], newest = time - oldest, answer = -1;
            for (int[] quote : quotes) {
                if (quote[2] > time) break;
                if (quote[0] == wanted && quote[1] >= newest) {
                    newest = quote[1];
                    answer = quote[3];
                }
            }
            answers[i] = answer;
        }
        return answers;
    }
}
