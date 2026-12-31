// stage: 1
import java.util.*;

/** Counts the lots traded in each spread. */
class SpreadVolume {
    private final Map<String, Long> volumes = new LinkedHashMap<>();
    private final Map<String, String> names = new HashMap<>(); // for the report

    void trade(String venue, int near, int far, int lots) {
        String key = venue + near + far;
        names.putIfAbsent(key, venue + " " + near + "-" + far);
        volumes.merge(key, (long) lots, Long::sum);
    }

    long volume(String venue, int near, int far) {
        return volumes.getOrDefault(venue + near + far, 0L);
    }

    List<String> report() {
        List<String> lines = new ArrayList<>();
        volumes.forEach((key, lots) -> lines.add(names.get(key) + " " + lots));
        return lines;
    }
}
