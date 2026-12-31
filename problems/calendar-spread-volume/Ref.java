import java.util.*;

/** Counts the lots traded in each spread. */
class SpreadVolume {
    private record Spread(String venue, int near, int far) {}

    private final Map<Spread, Long> volumes = new LinkedHashMap<>(); // in the order of the first trade

    void trade(String venue, int near, int far, int lots) {
        volumes.merge(new Spread(venue, near, far), (long) lots, Long::sum);
    }

    long volume(String venue, int near, int far) {
        return volumes.getOrDefault(new Spread(venue, near, far), 0L);
    }

    List<String> report() {
        List<String> lines = new ArrayList<>();
        volumes.forEach((s, lots) -> lines.add(s.venue() + " " + s.near() + "-" + s.far() + " " + lots));
        return lines;
    }
}
