// stage: 1
// Uses the statement in the wrong direction when two groups meet.
import java.util.*;

class SwapBook {
    /** `from` of one good are worth `to` of another, in lowest terms. */
    private record Rate(long from, long to) {
        static Rate of(long from, long to) {
            long d = gcd(from, to);
            return new Rate(from / d, to / d);
        }

        /** This rate leads from A to M, and `next` from M to B. The result leads from A to B. */
        Rate then(Rate next) {
            return of(from * next.from, to * next.to);
        }

        Rate reversed() {
            return new Rate(to, from);
        }

        private static long gcd(long a, long b) {
            return b == 0 ? a : gcd(b, a % b);
        }
    }

    private static class Good {
        List<Good> group = new ArrayList<>(List.of(this)); // all goods it can be compared with, itself included
        Rate toYardstick = new Rate(1, 1);                 // every group has one common yardstick

        Rate to(Good other) {
            return toYardstick.then(other.toYardstick.reversed());
        }
    }

    private final Map<String, Good> goods = new HashMap<>();

    boolean learn(int countA, String a, int countB, String b) {
        Good first = goods.computeIfAbsent(a, name -> new Good());
        Good second = goods.computeIfAbsent(b, name -> new Good());
        Rate stated = Rate.of(countA, countB);
        if (first.group == second.group) return first.to(second).equals(stated);

        if (first.group.size() >= second.group.size()) join(first, stated, second);
        else join(second, stated.reversed(), first);
        return true;
    }

    long[] compare(String a, String b) {
        Good first = goods.get(a), second = goods.get(b);
        if (first == null || second == null || first.group != second.group) return new long[0];
        Rate rate = first.to(second);
        return new long[] {rate.from, rate.to};
    }

    /** Moves the smaller group to the yardstick of the larger one. */
    private static void join(Good large, Rate largeToSmall, Good small) {
        Rate oldToNew = small.toYardstick.reversed().then(largeToSmall).then(large.toYardstick);
        for (Good good : small.group) {
            good.toYardstick = good.toYardstick.then(oldToNew);
            good.group = large.group;
            large.group.add(good);
        }
    }
}
