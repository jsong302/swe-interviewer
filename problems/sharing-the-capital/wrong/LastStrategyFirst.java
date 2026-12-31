// stage: 1
// Goes through the strategies from the front and reads the choice from the back,
// so among equal choices the last strategies decide and not the first ones.
import java.util.*;

class SharingCapital {
    private static final int LEFT_OUT = -1;

    static long[] shareCapital(int capital, int[][][] strategies) {
        // One unit of gain outweighs all the capital, so the best worth is the
        // highest gain first, and the least capital among equal gains.
        long unit = capital + 1;

        // best[c]: the highest worth of the strategies seen so far with c units of capital.
        long[] best = new long[capital + 1];
        int[][] choice = new int[strategies.length][capital + 1]; // the option to take at each amount of capital
        for (int i = 0; i < strategies.length; i++) {
            long[] later = best;
            best = later.clone();
            Arrays.fill(choice[i], LEFT_OUT);
            for (int option = 0; option < strategies[i].length; option++) {
                int size = strategies[i][option][0];
                long worth = strategies[i][option][1] * unit - size;
                for (int left = size; left <= capital; left++) {
                    long candidate = later[left - size] + worth;
                    if (candidate > best[left]) {
                        best[left] = candidate;
                        choice[i][left] = option;
                    }
                }
            }
        }

        long[] answer = new long[strategies.length + 1];
        int left = capital;
        for (int i = strategies.length - 1; i >= 0; i--) {
            int option = choice[i][left];
            answer[i + 1] = option;
            if (option != LEFT_OUT) {
                answer[0] += strategies[i][option][1];
                left -= strategies[i][option][0];
            }
        }
        return answer;
    }
}
