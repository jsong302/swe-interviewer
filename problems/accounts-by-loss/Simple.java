/** Counts for each account how many others must be called before it. */
class AccountsByLoss {
    static int[] order(int[] numbers, int[] profits, long[] since) {
        int[] out = new int[numbers.length];
        for (int i = 0; i < numbers.length; i++) {
            int before = 0;
            for (int j = 0; j < numbers.length; j++) {
                boolean first = profits[j] != profits[i] ? profits[j] < profits[i]
                        : since[j] != since[i] ? since[j] < since[i]
                        : numbers[j] < numbers[i];
                if (first) before++;
            }
            out[before] = numbers[i];
        }
        return out;
    }
}
