// stage: 1
import java.util.*;

/** Puts accounts in the order in which the risk desk should call them. */
class AccountsByLoss {
    private record Account(int number, int profit, long since) {}

    static int[] order(int[] numbers, int[] profits, long[] since) {
        List<Account> accounts = new ArrayList<>();
        for (int i = 0; i < numbers.length; i++) {
            accounts.add(new Account(numbers[i], profits[i], since[i]));
        }
        accounts.sort((a, b) -> {
            int byProfit = Integer.compare(a.profit(), b.profit());
            if (byProfit != 0) return byProfit;
            int bySince = Long.compare(a.since() / 1_000_000_000, b.since() / 1_000_000_000);
            if (bySince != 0) return bySince;
            return a.number() - b.number();
        });
        return accounts.stream().mapToInt(Account::number).toArray();
    }
}
