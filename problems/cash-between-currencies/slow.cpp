// stage: 1
// Follows every route to its end.
#include <array>
#include <vector>

namespace {

struct Search {
    const std::vector<std::array<long long, 4>>& offers;
    int target, most;
    std::array<long long, 2> best{0, 0};

    void follow(int currency, long long money, int count) {
        if (currency == target && (money > best[0] || (money == best[0] && count < best[1]))) best = {money, count};
        if (count == most) return;
        for (const auto& [sold, bought, rate, least] : offers)
            if (sold == currency && money >= least) follow(static_cast<int>(bought), money * rate / 1'000'000, count + 1);
    }
};

}  // namespace

std::array<long long, 2> convert(int currencies, const std::vector<std::array<long long, 4>>& offers, int start,
                                 long long amount, int target, int most) {
    Search search{offers, target, most};
    search.follow(start, amount, 0);
    return search.best;
}
