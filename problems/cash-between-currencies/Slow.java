// stage: 1
// Follows every route to its end.
import java.util.*;

class CashBetweenCurrencies {
    private final long[][] offers;
    private final int target, most;
    private long best = 0, conversions = 0;

    private CashBetweenCurrencies(long[][] offers, int target, int most) {
        this.offers = offers;
        this.target = target;
        this.most = most;
    }

    static long[] convert(int currencies, long[][] offers, int start, long amount, int target, int most) {
        CashBetweenCurrencies search = new CashBetweenCurrencies(offers, target, most);
        search.follow(start, amount, 0);
        return new long[] {search.best, search.conversions};
    }

    private void follow(int currency, long money, int count) {
        if (currency == target && (money > best || money == best && count < conversions)) {
            best = money;
            conversions = count;
        }
        if (count == most) return;
        for (long[] offer : offers) {
            if (offer[0] == currency && money >= offer[3]) follow((int) offer[1], money * offer[2] / 1_000_000, count + 1);
        }
    }
}
