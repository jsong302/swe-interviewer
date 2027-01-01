import java.util.*;
import java.util.stream.*;

public class Program {
    static List<String> log = new ArrayList<>();

    static int note(String step, int lots) {
        log.add(step + lots);
        return lots;
    }

    static void show(Object value) {
        System.out.println(value + " " + log);
        log.clear();
    }

    public static void main(String[] args) {
        List<Integer> orders = new ArrayList<>(List.of(40, 5, 30, 20));

        Stream<Integer> large = orders.stream()
                .filter(lots -> note("f", lots) >= 20)
                .map(lots -> note("m", lots) * 2);
        show("waiting");

        orders.add(0, 15);
        show(large.limit(2).toList());

        show(orders.stream()
                .map(lots -> note("m", lots))
                .sorted()
                .filter(lots -> note("f", lots) >= 20)
                .findFirst().get());
    }
}
