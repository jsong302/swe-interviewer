// stage: 1
// Gives every good of a group a whole number as its value. Such numbers can outgrow a long, although every answer is small.
import java.util.*;

class SwapBook {
    private final Map<String, List<String>> group = new HashMap<>();
    private final Map<String, Long> value = new HashMap<>();

    boolean learn(int countA, String a, int countB, String b) {
        for (String good : List.of(a, b)) {
            if (value.putIfAbsent(good, 1L) == null) group.put(good, new ArrayList<>(List.of(good)));
        }
        long[] known = compare(a, b);
        if (known.length > 0) return known[0] * countB == known[1] * countA;

        // countA * valueA * timesA must equal countB * valueB * timesB
        long timesA = countB * (value.get(b) / gcd(value.get(a), value.get(b)));
        long timesB = countA * (value.get(a) / gcd(value.get(a), value.get(b)));
        long common = gcd(timesA, timesB);
        for (String good : group.get(a)) value.merge(good, timesA / common, (x, y) -> x * y);
        for (String good : group.get(b)) value.merge(good, timesB / common, (x, y) -> x * y);
        List<String> all = group.get(a), moving = group.get(b);
        all.addAll(moving);
        for (String good : moving) group.put(good, all);
        return true;
    }

    long[] compare(String a, String b) {
        if (!value.containsKey(a) || group.get(a) != group.get(b)) return new long[0];
        long common = gcd(value.get(a), value.get(b));
        return new long[] {value.get(b) / common, value.get(a) / common};
    }

    private static long gcd(long a, long b) {
        return b == 0 ? a : gcd(b, a % b);
    }
}
