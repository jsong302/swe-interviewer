import java.util.*;

/** Keeps the orders in any order, and looks for the next one to serve again and again. */
class WaitingBuyOrders {
    private final List<int[]> orders = new ArrayList<>(); // id, price, time

    void add(int id, int price, int time) {
        orders.add(new int[] {id, price, time});
    }

    boolean cancel(int id) {
        return orders.removeIf(order -> order[0] == id);
    }

    boolean reprice(int id, int price, int time) {
        for (int[] order : orders) {
            if (order[0] == id) {
                order[1] = price;
                order[2] = time;
                return true;
            }
        }
        return false;
    }

    List<Integer> ids() {
        List<int[]> left = new ArrayList<>(orders);
        List<Integer> out = new ArrayList<>();
        while (!left.isEmpty()) {
            int[] next = left.get(0);
            for (int[] order : left) if (before(order, next)) next = order;
            left.remove(next);
            out.add(next[0]);
        }
        return out;
    }

    private static boolean before(int[] a, int[] b) {
        if (a[1] != b[1]) return a[1] > b[1];
        if (a[2] != b[2]) return a[2] < b[2];
        return a[0] < b[0];
    }
}
