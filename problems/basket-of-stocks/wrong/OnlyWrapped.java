// stage: 1
import java.util.*;

/** How many lots of each stock to buy. */
final class Basket {
    private final List<String> stocks;
    private final int[] lots;

    Basket(List<String> stocks, int[] lots) {
        this.stocks = Collections.unmodifiableList(stocks);
        this.lots = lots.clone();
    }

    List<String> stocks() { return stocks; }

    int[] lots() { return lots.clone(); }

    /** The same basket, but with other lots at one position. */
    Basket with(int at, int newLots) {
        int[] changed = lots.clone();
        changed[at] = newLots;
        return new Basket(stocks, changed);
    }

    @Override public String toString() {
        StringJoiner text = new StringJoiner(", ");
        for (int i = 0; i < lots.length; i++) text.add(stocks.get(i) + " " + lots[i]);
        return text.toString();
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
