import java.util.*;

public class Program {
    static List<String> log = new ArrayList<>();

    static int note(String step, int value) {
        log.add(step);
        return value;
    }

    static void show(Object value) {
        System.out.println(value + " " + log);
        log.clear();
    }

    static class Session {
        static int port = note("a", 9000);
        int tries = note("c", 3);
        Session() { log.add(state()); }
        String state() { return "tries " + tries; }
    }

    static class OrderSession extends Session {
        static final int MOST = 50;
        static int opened = note("b", 0);
        String desk;
        int lots = note("d", 10);
        OrderSession(String desk) {
            this.desk = desk;
            log.add(state());
        }
        @Override String state() { return desk + " " + lots + " " + tries; }
    }

    public static void main(String[] args) {
        show(OrderSession.MOST);
        show(new OrderSession("EQ").state());
        show(new OrderSession("FX").state());
    }
}
