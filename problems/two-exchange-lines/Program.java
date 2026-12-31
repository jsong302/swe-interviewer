import java.util.*;

public class Program {
    static class Line implements AutoCloseable {
        final String name;

        Line(String name) {
            this.name = name;
            System.out.println("open " + name);
        }

        @Override public void close() {
            System.out.println("close " + name);
            throw new IllegalStateException(name);
        }
    }

    static int lots() {
        int lots = 1;
        try {
            lots = 2;
            return lots;
        } finally {
            lots = 3;
        }
    }

    public static void main(String[] args) {
        try (Line a = new Line("A"); Line b = new Line("B")) {
            throw new IllegalStateException("send");
        } catch (IllegalStateException e) {
            List<String> others = new ArrayList<>();
            for (Throwable t : e.getSuppressed()) others.add(t.getMessage());
            System.out.println(e.getMessage() + " " + others);
        } finally {
            System.out.println("done");
        }
        System.out.println(lots());
    }
}
