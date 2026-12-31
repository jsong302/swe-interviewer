import java.util.ArrayList;
import java.util.List;

/** The record of the day that we show to auditors and to clients. */
class Journal {
    private record Line(String client, String text) {}

    private final List<Line> lines = new ArrayList<>();

    void write(String client, String text) {
        int number = lines.size() + 1;
        lines.add(new Line(client, number + " " + text));
    }

    /** The client's last lines, oldest first. */
    List<String> latest(String client, int count) {
        List<String> all = lines.stream()
                .filter(line -> line.client().equals(client))
                .map(Line::text)
                .toList();
        return all.subList(Math.max(0, all.size() - count), all.size());
    }
}
