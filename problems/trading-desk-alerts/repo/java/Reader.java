import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Makes conditions from their texts. */
class Reader {
    private final Market market;
    private final Map<String, Condition> known;

    Reader(Market market, Map<String, Condition> known) {
        this.market = market;
        this.known = known;
    }

    /** Returns null if the text uses a condition that does not exist. */
    Condition read(String text) {
        List<String> words = List.of(text.split(" "));
        String kind = words.get(0);
        if (!List.of("all", "any", "not").contains(kind)) {
            Market.What what = Market.What.valueOf(kind.toUpperCase(Locale.ROOT));
            return new Level(market, what, words.get(1), words.get(2).equals("above"), Long.parseLong(words.get(3)));
        }
        List<String> names = words.subList(1, words.size());
        if (!known.keySet().containsAll(names)) {
            return null;
        }
        List<Condition> parts = names.stream().map(known::get).toList();
        return switch (kind) {
            case "all" -> new Group(parts, Condition.Truth.FALSE);
            case "any" -> new Group(parts, Condition.Truth.TRUE);
            default -> new Opposite(parts.get(0));
        };
    }
}
