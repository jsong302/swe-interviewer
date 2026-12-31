// stage: 1
// Orders links of the same price by their ends instead of by their numbers.
import java.util.*;

class SiteNetwork {
    private record Link(int price, int number, int a, int b) {}

    private static final Comparator<Link> CHEAPEST_FIRST =
            Comparator.comparingInt(Link::price).thenComparingInt(Link::a).thenComparingInt(Link::b);

    /** The total price, and the numbers rented in increasing order. */
    private record Plan(long total, List<Integer> rented) {}

    static List<Long> joinSites(int sites, int[][] existing, int[][] offers, int[] ports) {
        List<Link> links = new ArrayList<>();
        for (int i = 0; i < offers.length; i++) links.add(new Link(offers[i][2], i, offers[i][0], offers[i][1]));
        links.sort(CHEAPEST_FIRST);
        Plan best = cheapest(sites, existing, links);

        int carrier = sites; // the carrier counts as one more site, and a port is a link to it
        for (int site = 0; site < sites; site++) {
            if (ports[site] > 0) links.add(new Link(ports[site], offers.length + site, site, carrier));
        }
        links.sort(CHEAPEST_FIRST);
        Plan withCarrier = cheapest(sites + 1, existing, links);

        // At equal prices the plan without ports has the smaller list.
        if (best == null || withCarrier != null && withCarrier.total() < best.total()) best = withCarrier;
        if (best == null) return List.of();
        List<Long> answer = new ArrayList<>();
        answer.add(best.total());
        for (int number : best.rented()) answer.add((long) number);
        return answer;
    }

    /** The cheapest plan that joins all sites, or null if there is none. The links are in order of price. */
    private static Plan cheapest(int sites, int[][] existing, List<Link> links) {
        Groups groups = new Groups(sites);
        for (int[] link : existing) groups.join(link[0], link[1]);
        long total = 0;
        List<Integer> rented = new ArrayList<>();
        for (Link link : links) {
            if (groups.join(link.a(), link.b())) {
                total += link.price();
                rented.add(link.number());
            }
        }
        if (groups.count > 1) return null;
        Collections.sort(rented);
        return new Plan(total, rented);
    }

    /** Which sites can already reach each other. */
    private static final class Groups {
        int count;
        private final int[] parent;
        private final int[] size;

        Groups(int sites) {
            count = sites;
            parent = new int[sites];
            size = new int[sites];
            for (int i = 0; i < sites; i++) parent[i] = i;
            Arrays.fill(size, 1);
        }

        /** Joins the groups of two sites. False if they were in the same group. */
        boolean join(int a, int b) {
            a = top(a);
            b = top(b);
            if (a == b) return false;
            int large = size[a] >= size[b] ? a : b;
            int small = large == a ? b : a;
            parent[small] = large;
            size[large] += size[small];
            count--;
            return true;
        }

        private int top(int site) {
            while (parent[site] != site) {
                parent[site] = parent[parent[site]];
                site = parent[site];
            }
            return site;
        }
    }
}
