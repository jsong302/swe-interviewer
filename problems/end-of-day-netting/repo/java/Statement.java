import java.util.ArrayList;
import java.util.List;

/** The daily statement that a member receives. */
final class Statement {
    private Statement() {}

    static List<String> lines(DayLedger ledger, String member) {
        List<String> lines = new ArrayList<>();
        for (String symbol : ledger.symbols(member)) {
            addLine(lines, symbol, ledger.shares(member, symbol));
        }
        addLine(lines, "CASH", ledger.cash(member));
        return lines;
    }

    private static void addLine(List<String> lines, String name, long amount) {
        if (amount != 0) {
            lines.add(name + " " + amount);
        }
    }
}
