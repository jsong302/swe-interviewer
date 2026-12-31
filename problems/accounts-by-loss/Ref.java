import java.util.*;

/** Puts accounts in the order in which the risk desk should call them. */
class AccountsByLoss {
    private record Account(int number, int profit, long since) {}

    static int[] order(int[] numbers, int[] profits, long[] since) {
        List<Account> accounts = new ArrayList<>();
        for (int i = 0; i < numbers.length; i++) {
            accounts.add(new Account(numbers[i], profits[i], since[i]));
        }
        accounts.sort(Comparator.comparingInt(Account::profit)
                .thenComparingLong(Account::since)
                .thenComparingInt(Account::number));
        return accounts.stream().mapToInt(Account::number).toArray();
    }
}
