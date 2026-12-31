// stage: 1
// For every position, tries every position it could have come from.
#include <algorithm>
#include <cstddef>
#include <cstdlib>
#include <limits>
#include <vector>

long long cheapest(const std::vector<int>& targets, const std::vector<int>& buy, const std::vector<int>& sell, int ticket, int risk,
                   int limit) {
    const int size = 2 * limit + 1;
    std::vector<long long> cost(size, std::numeric_limits<long long>::max() / 4), next(size);
    cost[limit] = 0;
    for (std::size_t step = 0; step < targets.size(); ++step) {
        const auto trade = [&](int lots) -> long long {
            if (lots == 0) return 0;
            return ticket + (lots > 0 ? static_cast<long long>(lots) * buy[step] : static_cast<long long>(-lots) * sell[step]);
        };
        for (int to = 0; to < size; ++to) {
            long long best = cost[to];
            for (int from = 0; from < size; ++from) best = std::min(best, cost[from] + trade(to - from));
            next[to] = best + static_cast<long long>(risk) * std::abs(to - limit - targets[step]);
        }
        cost.swap(next);
    }
    return cost[limit];
}
