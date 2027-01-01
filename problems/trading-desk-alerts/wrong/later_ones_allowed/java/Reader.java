import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Reads the texts of conditions. */
class Reader {
    private final Market market;
    private final Map<String, Condition> known;

    Reader(Market market, Map<String, Condition> known) {
        this.market = market;
        this.known = known;
    }

    /** Whether the condition with this number would depend on itself. */
    private static boolean leadsTo(Condition part, int number) {
        if (part.number == number) {
            return true;
        }
        for (Condition other : part.parts()) {
            if (leadsTo(other, number)) {
                return true;
            }
        }
        return false;
    }

    /** Returns null if the condition with this number may not use one that the text names. */
    Form read(String text, int number) {
        List<String> words = List.of(text.split(" "));
        String kind = words.get(0);
        if (!List.of("all", "any", "not").contains(kind)) {
            Ladder ladder = market.ladder(Market.What.valueOf(kind.toUpperCase(Locale.ROOT)), words.get(1));
            return new Level(ladder, words.get(2).equals("above"), Long.parseLong(words.get(3)));
        }
        List<Condition> parts = new ArrayList<>();
        for (String name : words.subList(1, words.size())) {
            Condition part = known.get(name);
            if (part == null || leadsTo(part, number)) {
                return null;
            }
            parts.add(part);
        }
        return switch (kind) {
            case "all" -> new Group(parts, Condition.Truth.FALSE);
            case "any" -> new Group(parts, Condition.Truth.TRUE);
            default -> new Opposite(parts.get(0));
        };
    }
}
