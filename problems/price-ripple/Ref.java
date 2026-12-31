import java.util.*;

class PriceRipple {
    private record Reader(int node, int weight) {}

    static long[] settle(long[] thresholds, int[][] links, long[][] updates) {
        int nodes = thresholds.length;
        List<List<Reader>> readers = new ArrayList<>();
        for (int i = 0; i < nodes; i++) readers.add(new ArrayList<>());
        for (int[] link : links) readers.get(link[0]).add(new Reader(link[1], link[2]));

        int[] order = sourcesFirst(readers);
        int[] rank = new int[nodes];
        for (int place = 0; place < nodes; place++) rank[order[place]] = place;

        long[] value = new long[nodes]; // always up to date with what the sources have published
        long[] published = new long[nodes];
        PriorityQueue<Integer> toDecide = new PriorityQueue<>(); // ranks
        for (long[] update : updates) {
            int source = (int) update[0];
            value[source] = update[1];
            toDecide.add(rank[source]);
            while (!toDecide.isEmpty()) {
                int node = order[toDecide.remove()];
                long change = value[node] - published[node];
                // A node may be queued twice. The second time its change is 0, below any threshold.
                if (Math.abs(change) < thresholds[node]) continue;
                published[node] = value[node];
                for (Reader reader : readers.get(node)) {
                    value[reader.node()] += reader.weight() * change;
                    toDecide.add(rank[reader.node()]);
                }
            }
        }
        return published;
    }

    /** Every node, each one after all the nodes that feed it. */
    private static int[] sourcesFirst(List<List<Reader>> readers) {
        int nodes = readers.size();
        int[] waitingFor = new int[nodes];
        for (List<Reader> targets : readers) for (Reader target : targets) waitingFor[target.node()]++;

        int[] order = new int[nodes];
        int found = 0;
        for (int node = 0; node < nodes; node++) if (waitingFor[node] == 0) order[found++] = node;
        for (int place = 0; place < found; place++) {
            for (Reader target : readers.get(order[place])) {
                if (--waitingFor[target.node()] == 0) order[found++] = target.node();
            }
        }
        return order;
    }
}
