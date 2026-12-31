// stage: 1
import java.util.*;

class PriceRipple {
    static long[] settle(long[] thresholds, int[][] links, long[][] updates) {
        int n = thresholds.length;
        List<List<int[]>> into = new ArrayList<>(), readers = new ArrayList<>();
        for (int i = 0; i < n; i++) { into.add(new ArrayList<>()); readers.add(new ArrayList<>()); }
        int[] waiting = new int[n], order = new int[n], rank = new int[n];
        for (int[] l : links) { into.get(l[1]).add(l); readers.get(l[0]).add(l); waiting[l[1]]++; }
        int found = 0;
        for (int i = 0; i < n; i++) if (waiting[i] == 0) order[found++] = i;
        for (int p = 0; p < n; p++) { rank[order[p]] = p; for (int[] l : readers.get(order[p])) if (--waiting[l[1]] == 0) order[found++] = l[1]; }
        long[] published = new long[n];
        for (long[] u : updates) {
            TreeSet<Integer> todo = new TreeSet<>(List.of(rank[(int) u[0]]));
            while (!todo.isEmpty()) {
                int node = order[todo.pollFirst()];
                long value = into.get(node).isEmpty() ? u[1] : 0;
                for (int[] l : into.get(node)) value += l[2] * published[l[0]];
                if (Math.abs(value - published[node]) < thresholds[node]) continue;
                published[node] = value;
                for (int[] l : readers.get(node)) todo.add(rank[l[1]]);
            }
        }
        return published;
    }
}
