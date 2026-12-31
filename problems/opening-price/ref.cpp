#include <algorithm>
#include <array>
#include <cstdlib>
#include <tuple>
#include <vector>

std::array<long long, 2> opening(const std::vector<std::array<int, 2>>& buys, const std::vector<std::array<int, 2>>& sells, int last) {
    struct Change {
        int price, wanted, offered;
    };
    std::vector<Change> changes;
    changes.reserve(buys.size() + sells.size());
    long long wanted = 0, offered = 0;
    for (const auto& [limit, size] : buys) {
        wanted += size;
        changes.push_back({limit + 1, -size, 0});  // one tick above its limit, a buyer drops out
    }
    for (const auto& [limit, size] : sells) changes.push_back({limit, 0, size});
    std::sort(changes.begin(), changes.end(), [](const Change& a, const Change& b) { return a.price < b.price; });

    std::tuple<long long, long long, int> best{0, 0, 0};
    std::array<long long, 2> result{0, 0};
    int low = 0;  // the first price of the current range
    for (const Change& next : changes) {
        if (next.price > low) {
            // Every price from `low` up to `next.price - 1` gives the same trade, so take the one closest to `last`.
            const int price = std::min(std::max(last, low), next.price - 1);
            const long long volume = std::min(wanted, offered);
            const std::tuple rank{volume, -std::abs(wanted - offered), -std::abs(price - last)};
            if (volume > 0 && rank > best) {
                best = rank;
                result = {price, volume};
            }
            low = next.price;
        }
        wanted += next.wanted;
        offered += next.offered;
    }
    return result;  // above the last change nobody buys
}
