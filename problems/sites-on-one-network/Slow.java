// stage: 1
// Before it takes an offer, it walks the links it has so far to see whether the two ends are joined.
import java.util.*;

class SiteNetwork {
    static List<Long> joinSites(int sites, int[][] existing, int[][] offers, int[] ports) {
        List<int[]> links = new ArrayList<>();
        for (int i = 0; i < offers.length; i++) links.add(new int[] {offers[i][2], i, offers[i][0], offers[i][1]});
        List<Long> direct = cheapest(sites, existing, links);
        for (int s = 0; s < sites; s++) if (ports[s] > 0) links.add(new int[] {ports[s], offers.length + s, s, sites});
        List<Long> carrier = cheapest(sites + 1, existing, links);
        if (direct.isEmpty()) return carrier;
        return carrier.isEmpty() || direct.get(0) <= carrier.get(0) ? direct : carrier;
    }

    static List<Long> cheapest(int sites, int[][] existing, List<int[]> links) {
        List<List<Integer>> next = new ArrayList<>();
        for (int i = 0; i < sites; i++) next.add(new ArrayList<>());
        for (int[] e : existing) connect(next, e[0], e[1]);
        links.sort(Comparator.<int[]>comparingInt(l -> l[0]).thenComparingInt(l -> l[1]));
        long total = 0;
        List<Long> rented = new ArrayList<>();
        for (int[] l : links) {
            if (reached(next, l[2]).get(l[3])) continue;
            connect(next, l[2], l[3]);
            total += l[0];
            rented.add((long) l[1]);
        }
        if (reached(next, 0).cardinality() < sites) return List.of();
        Collections.sort(rented);
        rented.add(0, total);
        return rented;
    }

    static void connect(List<List<Integer>> next, int a, int b) {
        next.get(a).add(b);
        next.get(b).add(a);
    }

    static BitSet reached(List<List<Integer>> next, int from) {
        BitSet seen = new BitSet();
        Deque<Integer> todo = new ArrayDeque<>(List.of(from));
        seen.set(from);
        while (!todo.isEmpty()) {
            for (int site : next.get(todo.pop())) {
                if (!seen.get(site)) {
                    seen.set(site);
                    todo.push(site);
                }
            }
        }
        return seen;
    }
}
