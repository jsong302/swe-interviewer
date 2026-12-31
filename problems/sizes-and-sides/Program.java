import java.util.*;

public class Program {
    public static void main(String[] args) {
        int price = 65_536;
        int size = 65_537;
        long value = price * size;
        long other = (long) price * size;
        System.out.println(value + " " + other);

        char side = 'B';
        System.out.println(side + 1 + " " + (char) (side + 1));

        short lots = 10;
        lots += 2.9;
        System.out.println(lots);

        int change = -7;
        System.out.println(change / 2 + " " + change % 2 + " " + Math.floorMod(change, 2));

        List<Integer> sizes = new ArrayList<>(List.of(2, 3, 1, 4));
        int one = 1;
        Integer two = 2;
        sizes.remove(one);
        sizes.remove(two);
        System.out.println(sizes);
    }
}
