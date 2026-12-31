// stage: 1
import java.util.*;

/** Counts the lots traded in each spread. */
class SpreadVolume {
    /** One spread at one exchange. */
    private static final class Spread {
        private final String venue;
        private final int[] months;

        Spread(String venue, int[] months) {
            this.venue = venue;
            this.months = months;
        }

        @Override public boolean equals(Object other) {
            return other instanceof Spread s && venue.equals(s.venue) && Arrays.equals(months, s.months);
        }

        @Override public int hashCode() {
            return Objects.hash(venue, Arrays.hashCode(months));
        }

        @Override public String toString() {
            return venue + " " + months[0] + "-" + months[1];
        }
    }

    private final Map<Spread, Long> volumes = new LinkedHashMap<>(); // in the order of the first trade
    private final int[] months = new int[2]; // saves creating an array for every call

    void trade(String venue, int near, int far, int lots) {
        volumes.merge(spread(venue, near, far), (long) lots, Long::sum);
    }

    long volume(String venue, int near, int far) {
        return volumes.getOrDefault(spread(venue, near, far), 0L);
    }

    List<String> report() {
        List<String> lines = new ArrayList<>();
        volumes.forEach((spread, lots) -> lines.add(spread + " " + lots));
        return lines;
    }

    private Spread spread(String venue, int near, int far) {
        months[0] = near;
        months[1] = far;
        return new Spread(venue, months);
    }
}
