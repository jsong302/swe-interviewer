// stage: 1
import java.util.*;

/** Keeps only one text and reads it again for every question. */
final class Basket {
    private final String text;

    Basket(List<String> stocks, int[] lots) {
        String all = "";
        for (int i = 0; i < lots.length; i++) all += (i == 0 ? "" : ", ") + stocks.get(i) + " " + lots[i];
        text = all;
    }

    List<String> stocks() {
        List<String> out = new ArrayList<>();
        for (String part : text.split(", ")) out.add(part.split(" ")[0]);
        return out;
    }

    int[] lots() {
        String[] parts = text.split(", ");
        int[] out = new int[parts.length];
        for (int i = 0; i < out.length; i++) out[i] = Integer.parseInt(parts[i].split(" ")[1]);
        return out;
    }

    Basket with(int at, int newLots) {
        int[] mine = lots();
        mine[at] = newLots;
        return new Basket(stocks(), mine);
    }

    @Override public String toString() { return text; }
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
