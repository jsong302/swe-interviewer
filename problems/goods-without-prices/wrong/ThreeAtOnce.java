// stage: 1
// Multiplies three counts before bringing the result to lowest terms, which can outgrow a long.
import java.util.*;

class SwapBook {
    private final Map<String, String> parent = new HashMap<>();
    private final Map<String, long[]> rate = new HashMap<>(); // {x, y}: x of a good are worth y of its parent

    boolean learn(int countA, String a, int countB, String b) {
        for (String good : List.of(a, b)) {
            if (parent.putIfAbsent(good, good) == null) rate.put(good, new long[] {1, 1});
        }
        String topA = top(a), topB = top(b);
        long[] ra = rate.get(a), rb = rate.get(b);
        if (topA.equals(topB)) return ra[1] * rb[0] * countA == rb[1] * ra[0] * countB;
        parent.put(topA, topB);
        rate.put(topA, lowest(ra[1] * countA * rb[0], ra[0] * countB * rb[1]));
        return true;
    }

    long[] compare(String a, String b) {
        if (!parent.containsKey(a) || !parent.containsKey(b) || !top(a).equals(top(b))) return new long[0];
        long[] ra = rate.get(a), rb = rate.get(b);
        return lowest(ra[0] * rb[1], ra[1] * rb[0]);
    }

    private String top(String good) {
        String above = parent.get(good);
        if (above.equals(good)) return good;
        String top = top(above);
        if (!top.equals(above)) {
            long[] r = rate.get(good), next = rate.get(above);
            rate.put(good, lowest(r[0] * next[0], r[1] * next[1]));
            parent.put(good, top);
        }
        return top;
    }

    private static long[] lowest(long x, long y) {
        long a = x, b = y;
        while (b != 0) {
            long rest = a % b;
            a = b;
            b = rest;
        }
        return new long[] {x / a, y / a};
    }
}
