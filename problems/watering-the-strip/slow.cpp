// stage: 1
// For each sprinkler, from left to right, finds the smallest number that waters everything up to its end.
#include <algorithm>
#include <array>
#include <cstddef>
#include <vector>

int fewest(int length, const std::vector<std::array<int, 2>>& sprinklers) {
    struct Stretch {
        long long start, end;
        int used;
    };
    std::vector<Stretch> stretches;
    for (const auto& [position, reach] : sprinklers)
        stretches.push_back({static_cast<long long>(position) - reach, static_cast<long long>(position) + reach, 0});
    std::sort(stretches.begin(), stretches.end(), [](const Stretch& a, const Stretch& b) { return a.end < b.end; });

    constexpr int never = 1'000'000'000;
    int best = never;
    for (std::size_t i = 0; i < stretches.size(); ++i) {
        Stretch& last = stretches[i];
        last.used = last.start <= 0 ? 1 : never;
        for (std::size_t j = 0; j < i; ++j)
            if (stretches[j].end >= last.start) last.used = std::min(last.used, stretches[j].used + 1);
        if (last.start <= length && last.end >= length) best = std::min(best, last.used);
    }
    return best >= never ? -1 : best;
}
