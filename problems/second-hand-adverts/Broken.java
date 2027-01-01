import java.util.*;

/** Numbers run 1, 2, 3, ... in the order the adverts were added. */
record Advert(long price, long number, String id) {}

/** What one request returns: the adverts, and the cursor to send for the page after them. */
record Page(List<Advert> adverts, String cursor) {}

/** The adverts that are online, cheapest first. Those with the same price are in the order they were added. */
class AdvertList {
    private static final Comparator<Advert> ORDER =
            Comparator.comparingLong(Advert::price).thenComparingLong(Advert::number);

    private final List<Advert> adverts = new ArrayList<>();
    private final Map<String, Advert> byId = new HashMap<>();
    private long added;

    boolean add(String id, long price) {
        if (byId.containsKey(id)) return false;
        Advert advert = new Advert(price, ++added, id);
        adverts.add(firstAfter(advert), advert);
        byId.put(id, advert);
        return true;
    }

    boolean remove(String id) {
        Advert advert = byId.remove(id);
        if (advert == null) return false;
        adverts.remove(firstAfter(advert) - 1);
        return true;
    }

    /** Up to `size` adverts after the cursor. */
    Page page(String cursor, int size) {
        int start = cursor.isEmpty() ? 0 : after(cursor);
        List<Advert> found = List.copyOf(adverts.subList(start, Math.min(start + size, adverts.size())));
        if (found.isEmpty()) return new Page(found, cursor);
        Advert last = found.get(found.size() - 1);
        return new Page(found, last.price() + ":" + last.id());
    }

    private int after(String cursor) {
        String[] parts = cursor.split(":");
        long price = Long.parseLong(parts[0]);
        int place = firstAfter(new Advert(price, 0, ""));
        while (place < adverts.size() && adverts.get(place).price() == price) {
            if (adverts.get(place++).id().equals(parts[1])) break;
        }
        return place;
    }

    /** The place of the first advert that comes after this one. */
    private int firstAfter(Advert advert) {
        int low = 0;
        int high = adverts.size();
        while (low < high) {
            int middle = (low + high) >>> 1;
            if (ORDER.compare(adverts.get(middle), advert) <= 0) low = middle + 1;
            else high = middle;
        }
        return low;
    }
}

/** A test bench: the list and its readers. Each reader sends back the cursor that came with the page before. */
class Site {
    private final AdvertList list = new AdvertList();
    private final Map<String, String> cursors = new HashMap<>();  // reader -> cursor

    boolean add(String id, long price) { return list.add(id, price); }

    boolean remove(String id) { return list.remove(id); }

    List<String> nextPage(String reader, int size) {
        Page page = list.page(cursors.getOrDefault(reader, ""), size);
        cursors.put(reader, page.cursor());
        return page.adverts().stream().map(Advert::id).toList();
    }
}
