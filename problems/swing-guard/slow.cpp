// stage: 1
// Looks back over the whole window for every price.
#include <algorithm>
#include <cstddef>
#include <vector>

std::vector<long long> pauses(const std::vector<long long>& times, const std::vector<int>& prices, long long window, int limit,
                              long long cooldown) {
    std::vector<long long> paused;
    std::size_t first = 0;
    long long resumeAt = 0;
    for (std::size_t i = 0; i < times.size(); ++i) {
        const long long now = times[i];
        if (now < resumeAt) {
            first = i + 1;
            continue;
        }
        while (first < i && times[first + 1] <= now - window) ++first;
        const auto [low, high] = std::minmax_element(prices.begin() + first, prices.begin() + i + 1);
        if (*high - *low >= limit) {
            paused.push_back(now);
            first = i + 1;
            resumeAt = now + cooldown;
        }
    }
    return paused;
}
