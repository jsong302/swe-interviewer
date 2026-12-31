import java.util.*;

/** Copies the items for each reader, and drops them one by one. */
class LastItems<T> implements Iterable<T> {
    private final int capacity;
    private final List<T> kept = new ArrayList<>();

    LastItems(int capacity) { this.capacity = capacity; }

    void add(T item) {
        kept.add(item);
        if (kept.size() > capacity) kept.remove(0);
    }

    @Override public Iterator<T> iterator() {
        LinkedList<T> left = new LinkedList<>(kept);
        return new Iterator<>() {
            @Override public boolean hasNext() { return !left.isEmpty(); }

            @Override public T next() { return left.removeFirst(); }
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
