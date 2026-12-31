// stage: 1
// Keeps the statements as links and searches for a way from one good to the other every time.
import java.util.*;

class SwapBook {
    private record Link(String to, long from, long into) {}

    private final Map<String, List<Link>> links = new HashMap<>();

    boolean learn(int countA, String a, int countB, String b) {
        long[] known = compare(a, b);
        if (known.length > 0) return known[0] * countB == known[1] * countA;
        links.computeIfAbsent(a, k -> new ArrayList<>()).add(new Link(b, countA, countB));
        links.computeIfAbsent(b, k -> new ArrayList<>()).add(new Link(a, countB, countA));
        return true;
    }

    long[] compare(String a, String b) {
        if (!links.containsKey(a) || !links.containsKey(b)) return new long[0];
        Map<String, long[]> rates = new HashMap<>(Map.of(a, new long[] {1, 1}));
        Deque<String> waiting = new ArrayDeque<>(List.of(a));
        while (!waiting.isEmpty()) {
            String good = waiting.poll();
            long[] rate = rates.get(good);
            if (good.equals(b)) return rate;
            for (Link link : links.get(good)) {
                if (rates.containsKey(link.to)) continue;
                long d = gcd(link.from, link.into), x = rate[0] * (link.from / d), y = rate[1] * (link.into / d);
                d = gcd(x, y);
                rates.put(link.to, new long[] {x / d, y / d});
                waiting.add(link.to);
            }
        }
        return new long[0];
    }

    private static long gcd(long a, long b) {
        return b == 0 ? a : gcd(b, a % b);
    }
}
