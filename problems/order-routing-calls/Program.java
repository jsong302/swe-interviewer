public class Program {
    static class Order { String name() { return "order"; } }
    static class Limit extends Order { @Override String name() { return "limit"; } }
    static class Market extends Order { @Override String name() { return "market"; } }

    static class Router {
        String send(Order order) { return "A " + order.name(); }
        String send(Limit limit) { return "B " + (limit == null ? "nothing" : limit.name()); }
    }

    static class Backup extends Router {
        @Override String send(Order order) { return "C " + order.name(); }
        String send(Market market) { return "D " + market.name(); }
    }

    static String count(long lots) { return "long"; }
    static String count(Integer lots) { return "Integer"; }
    static String count(Object lots) { return "Object"; }

    public static void main(String[] args) {
        Router router = new Backup();
        Order first = new Limit();
        System.out.println(router.send(first));
        System.out.println(router.send(new Limit()));
        System.out.println(router.send(new Market()));
        System.out.println(router.send(null));

        Integer lots = 5;
        System.out.println(count(5) + " " + count(lots) + " " + count('5') + " " + count(2.5));
    }
}
