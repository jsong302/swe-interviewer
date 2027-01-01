import java.util.*;

/** Keeps one pair for each position. A pair holds a text and a number, and cannot change. */
final class Basket {
    private final List<Map.Entry<String, Integer>> pairs = new ArrayList<>();

    Basket(List<String> stocks, int[] lots) {
        for (int i = 0; i < lots.length; i++) pairs.add(Map.entry(stocks.get(i), lots[i]));
    }

    List<String> stocks() { return pairs.stream().map(Map.Entry::getKey).toList(); }

    int[] lots() { return pairs.stream().mapToInt(Map.Entry::getValue).toArray(); }

    Basket with(int at, int newLots) {
        int[] mine = lots();
        mine[at] = newLots;
        return new Basket(stocks(), mine);
    }

    @Override public String toString() {
        String all = "";
        for (Map.Entry<String, Integer> pair : pairs) {
            all += (all.isEmpty() ? "" : ", ") + pair.getKey() + " " + pair.getValue();
        }
        return all;
    }
}

/** Connects your class to the tests. Leave it as it is. */
class BasketUsers {
    private final List<String> stocks;
    private final int[] lots;
    private final List<Basket> baskets = new ArrayList<>();

    BasketUsers(List<String> stocks, int[] lots) {
        this.stocks = stocks;
        this.lots = lots;
        baskets.add(new Basket(stocks, lots));
    }

    /** Makes one more basket from an old one. */
    void with(int basket, int at, int newLots) {
        baskets.add(baskets.get(basket).with(at, newLots));
    }

    /** The builder goes on working with its own list and array. */
    void build(int at, String stock, int newLots) {
        stocks.set(at, stock);
        lots[at] = newLots;
    }

    /** A screen asks a basket for its contents and writes into what it got. */
    void screen(int basket, int at, String stock, int newLots) {
        try {
            baskets.get(basket).stocks().set(at, stock);
        } catch (UnsupportedOperationException e) {
            // also fine
        }
        baskets.get(basket).lots()[at] = newLots;
    }

    /** What a reader finds in the list and the array of one basket. */
    List<String> read(int basket) {
        List<String> stocks = baskets.get(basket).stocks();
        int[] lots = baskets.get(basket).lots();
        List<String> lines = new ArrayList<>();
        for (int i = 0; i < stocks.size(); i++) lines.add(stocks.get(i) + " " + lots[i]);
        return lines;
    }

    /** The text of every basket. */
    List<String> show() {
        List<String> lines = new ArrayList<>();
        for (Basket basket : baskets) lines.add(basket.toString());
        return lines;
    }
}
