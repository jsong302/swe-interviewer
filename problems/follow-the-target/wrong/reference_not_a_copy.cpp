// stage: 1
// `traded` is a reference and not a copy, so the cost of staying is overwritten.
#include <algorithm>
#include <cstddef>
#include <cstdlib>
#include <limits>
#include <vector>

long long cheapest(const std::vector<int>& targets, const std::vector<int>& buy, const std::vector<int>& sell, int ticket, int risk,
                   int limit) {
    constexpr long long unreachable = std::numeric_limits<long long>::max() / 4;  // leaves room to add costs
    const int size = 2 * limit + 1;                                               // slot s stands for position s - limit

    std::vector<long long> cost(size, unreachable);  // lowest cost so far of standing at each position
    cost[limit] = 0;
    for (std::size_t step = 0; step < targets.size(); ++step) {
        // Lowest cost of reaching each slot one lot at a time, leaving out the ticket.
        std::vector<long long>& traded = cost;
        for (int slot = 1; slot < size; ++slot) traded[slot] = std::min(traded[slot], traded[slot - 1] + buy[step]);
        for (int slot = size - 2; slot >= 0; --slot) traded[slot] = std::min(traded[slot], traded[slot + 1] + sell[step]);

        for (int slot = 0; slot < size; ++slot) {
            const long long miss = std::abs(slot - limit - targets[step]);
            cost[slot] = std::min(cost[slot], traded[slot] + ticket) + risk * miss;
        }
    }
    return cost[limit];
}
