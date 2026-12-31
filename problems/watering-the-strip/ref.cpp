#include <algorithm>
#include <array>
#include <utility>
#include <vector>

int fewest(int length, const std::vector<std::array<int, 2>>& sprinklers) {
    std::vector<std::pair<long long, long long>> stretches;  // where the water of each sprinkler starts and ends
    stretches.reserve(sprinklers.size());
    for (const auto& [position, reach] : sprinklers) {
        const long long centre = position;
        stretches.emplace_back(centre - reach, centre + reach);
    }
    std::sort(stretches.begin(), stretches.end());

    int used = 0;
    long long wet = 0;       // with the sprinklers used so far, everything from 0 to here is wet
    long long farthest = 0;  // how far one more sprinkler can take it without leaving a gap
    auto next = stretches.cbegin();
    while (wet < length) {
        for (; next != stretches.cend() && next->first <= wet; ++next) farthest = std::max(farthest, next->second);
        if (farthest == wet) return -1;
        wet = farthest;
        ++used;
    }
    return used;
}
