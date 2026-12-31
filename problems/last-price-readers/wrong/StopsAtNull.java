// stage: 1
import java.util.*;

/** Keeps the last items that were added, up to a fixed number. */
class LastItems<T> implements Iterable<T> {
    private final Object[] items;
    private long added;

    LastItems(int capacity) { items = new Object[capacity]; }

    void add(T item) { items[(int) (added++ % items.length)] = item; }

    /** From the oldest item kept to the newest. */
    @Override public Iterator<T> iterator() {
        return new Iterator<>() {
            private long at = Math.max(0, added - items.length);

            @Override public boolean hasNext() { return at < added && items[(int) (at % items.length)] != null; }

            @Override @SuppressWarnings("unchecked") public T next() {
                if (!hasNext()) throw new NoSuchElementException();
                return (T) items[(int) (at++ % items.length)];
            }
        };
    }
}

/** Connects your class to the tests. Leave it as it is. */
class PriceReaders {
    private final LastItems<Integer> prices;
    private final LastItems<String> texts; // the same prices, written out
    private final Map<Integer, Iterator<Integer>> readers = new HashMap<>();

    PriceReaders(int capacity) {
        prices = new LastItems<>(capacity);
        texts = new LastItems<>(capacity);
    }

    void add(Integer price) {
        prices.add(price);
        texts.add(price == null ? null : price.toString());
    }

    void open(int reader) { readers.put(reader, prices.iterator()); }

    boolean hasNext(int reader) { return readers.get(reader).hasNext(); }

    Object next(int reader) {
        try {
            return readers.get(reader).next();
        } catch (NoSuchElementException e) {
            return "end";
        }
    }

    List<String> all() {
        List<String> out = new ArrayList<>();
        for (String text : texts) out.add(text);
        return out;
    }
}
