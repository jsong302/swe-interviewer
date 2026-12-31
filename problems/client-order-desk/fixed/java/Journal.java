import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** The record of the day that we show to auditors and to clients. */
class Journal {
    private final Map<String, List<String>> linesByClient = new HashMap<>();
    private int written;

    void write(String client, String text) {
        written++;
        linesByClient.computeIfAbsent(client, c -> new ArrayList<>()).add(written + " " + text);
    }

    /** The client's last lines, oldest first. */
    List<String> latest(String client, int count) {
        List<String> all = linesByClient.getOrDefault(client, List.of());
        return List.copyOf(all.subList(Math.max(0, all.size() - count), all.size()));
    }
}
