import java.util.*;

/** Works on the texts and on whole millionths, and goes through all messages for every question. */
class LotsAtEachPrice {
    private final List<Long> prices = new ArrayList<>();
    private final List<Long> lots = new ArrayList<>();

    void add(String price, long count) {
        prices.add(millionths(price));
        lots.add(count);
    }

    long at(String price) {
        long sum = 0;
        for (int i = 0; i < prices.size(); i++) if (prices.get(i) == millionths(price)) sum += lots.get(i);
        return sum;
    }

    List<String> report() {
        List<String> lines = new ArrayList<>();
        for (long price : new TreeSet<>(prices)) {
            String text = text(price);
            lines.add(text + " " + at(text));
        }
        return lines;
    }

    private static long millionths(String price) {
        int point = price.indexOf('.');
        String whole = point < 0 ? price : price.substring(0, point);
        String rest = point < 0 ? "" : price.substring(point + 1);
        while (rest.length() < 6) rest += "0";
        return Long.parseLong(whole + rest);
    }

    private static String text(long price) {
        long size = Math.abs(price);
        String rest = String.valueOf(1_000_000 + size % 1_000_000).substring(1);
        while (rest.endsWith("0")) rest = rest.substring(0, rest.length() - 1);
        return (price < 0 ? "-" : "") + size / 1_000_000 + (rest.isEmpty() ? "" : "." + rest);
    }
}
