import java.util.*;

/** Keeps every trade and reads all of them for each question. */
class SpreadVolume {
    private final List<String> names = new ArrayList<>();
    private final List<Integer> sizes = new ArrayList<>();

    void trade(String venue, int near, int far, int lots) {
        names.add(venue + " " + near + "-" + far);
        sizes.add(lots);
    }

    long volume(String venue, int near, int far) {
        return total(venue + " " + near + "-" + far);
    }

    List<String> report() {
        List<String> lines = new ArrayList<>();
        for (int i = 0; i < names.size(); i++) {
            String name = names.get(i);
            if (names.indexOf(name) == i) lines.add(name + " " + total(name));
        }
        return lines;
    }

    private long total(String name) {
        long sum = 0;
        for (int i = 0; i < names.size(); i++) if (names.get(i).equals(name)) sum += sizes.get(i);
        return sum;
    }
}
