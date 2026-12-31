import java.util.*;

class TakingTurns {
    /** The turn on which an order will get its final lot. */
    private record Completion(long round, int number, long lots) {}

    static long[] fills(String[] kinds, long[] values) {
        int orders = 0;
        for (String kind : kinds) if (kind.equals("ORDER")) orders++;

        OpenOrders open = new OpenOrders(orders);
        long[] filled = new long[orders + 1];
        long[] joined = new long[orders + 1]; // the round in which each order arrived
        PriorityQueue<Completion> completions = new PriorityQueue<>(
                Comparator.comparingLong(Completion::round).thenComparingInt(Completion::number));
        long round = 0;
        int last = 0; // the order that got the latest lot
        int newest = 0;

        for (int i = 0; i < kinds.length; i++) {
            switch (kinds[i]) {
                case "ORDER" -> {
                    newest++;
                    joined[newest] = round;
                    open.add(newest);
                    completions.add(new Completion(round + values[i] - 1, newest, values[i]));
                }
                case "CANCEL" -> {
                    int number = (int) values[i];
                    if (open.contains(number)) {
                        filled[number] = round - joined[number] + (number <= last ? 1 : 0);
                        open.remove(number);
                    }
                }
                default -> {
                    long left = values[i];
                    while (left > 0 && open.count() > 0) {
                        Completion next = completions.peek();
                        if (!open.contains(next.number())) {
                            completions.remove();
                            continue;
                        }
                        long served = open.upTo(last);
                        long needed = (next.round() - round) * open.count() + open.upTo(next.number()) - served;
                        if (needed <= left) {
                            completions.remove();
                            left -= needed;
                            round = next.round();
                            last = next.number();
                            filled[last] = next.lots();
                            open.remove(last);
                        } else { // nobody completes, so the turns are regular
                            long turns = served + left - 1;
                            round += turns / open.count();
                            last = open.nth((int) (turns % open.count()) + 1);
                            left = 0;
                        }
                    }
                }
            }
        }
        for (int number = 1; number <= orders; number++) {
            if (open.contains(number)) filled[number] = round - joined[number] + (number <= last ? 1 : 0);
        }
        return Arrays.copyOfRange(filled, 1, orders + 1);
    }

    /** Which order numbers are open. Counting, finding and closing all take logarithmic time. */
    private static final class OpenOrders {
        private final int[] tree;
        private final BitSet members = new BitSet();
        private int count;

        OpenOrders(int size) { tree = new int[size + 1]; }

        int count() { return count; }

        boolean contains(int number) { return members.get(number); }

        void add(int number) { members.set(number); change(number, 1); }

        void remove(int number) { members.clear(number); change(number, -1); }

        private void change(int number, int by) {
            count += by;
            for (int i = number; i < tree.length; i += i & -i) tree[i] += by;
        }

        /** How many open orders have this number or a lower one. */
        int upTo(int number) {
            int total = 0;
            for (int i = number; i > 0; i &= i - 1) total += tree[i];
            return total;
        }

        /** The number of the nth open order, counting from 1. */
        int nth(int n) {
            int number = 0;
            for (int step = Integer.highestOneBit(tree.length); step > 0; step >>= 1) {
                if (number + step < tree.length && tree[number + step] < n) {
                    number += step;
                    n -= tree[number];
                }
            }
            return number + 1;
        }
    }
}
