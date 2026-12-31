// stage: 1
// Adds up all orders again for every price that could matter.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <set>
#include <tuple>
#include <vector>

std::array<long long, 2> opening(const std::vector<std::array<int, 2>>& buys, const std::vector<std::array<int, 2>>& sells, int last) {
    std::set<int> prices{last};
    for (const auto& [limit, size] : buys) prices.insert({limit, limit + 1});
    for (const auto& [limit, size] : sells) prices.insert({limit - 1, limit});
    std::tuple<long long, long long, int> best{0, 0, 0};
    std::array<long long, 2> result{0, 0};
    for (const int price : prices) {
        long long wanted = 0, offered = 0;
        for (const auto& [limit, size] : buys) wanted += limit >= price ? size : 0;
        for (const auto& [limit, size] : sells) offered += limit <= price ? size : 0;
        const long long volume = std::min(wanted, offered);
        const std::tuple rank{volume, -std::abs(wanted - offered), -std::abs(price - last)};
        if (volume > 0 && rank > best) {
            best = rank;
            result = {price, volume};
        }
    }
    return result;
}
