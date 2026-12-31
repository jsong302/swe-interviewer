import java.util.*;

public class Program {
    static final String DESK = "EQ";

    public static void main(String[] args) {
        Integer first = 100;
        Integer second = 100;
        System.out.println((first == second) + " " + first.equals(second));

        Long account = 100L;
        System.out.println((account == 100) + " " + account.equals(100));

        Map<Long, String> owners = new HashMap<>();
        owners.put(100L, "ana");
        System.out.println(owners.get(account) + " " + owners.get(first));

        Integer total = first + second;
        System.out.println((total == first + second) + " " + total.equals(first + second));

        String desk = DESK;
        String a = "EQ1";
        String b = DESK + 1;
        String c = desk + 1;
        System.out.println((a == b) + " " + (a == c) + " " + a.equals(c));
    }
}
