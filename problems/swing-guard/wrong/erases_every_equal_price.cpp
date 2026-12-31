// stage: 1
// multiset::erase(value) removes every equal price, not just the one that expired.
#include <cstddef>
#include <set>
#include <vector>

std::vector<long long> pauses(const std::vector<long long>& times, const std::vector<int>& prices, long long window, int limit,
                              long long cooldown) {
    std::multiset<int> inForce;
    std::vector<long long> paused;
    std::size_t first = 0;
    long long resumeAt = 0;
    for (std::size_t i = 0; i < times.size(); ++i) {
        const long long now = times[i];
        if (now < resumeAt) {
            first = i + 1;
            continue;
        }
        while (first < i && times[first + 1] <= now - window) inForce.erase(prices[first++]);
        inForce.insert(prices[i]);
        if (*inForce.rbegin() - *inForce.begin() >= limit) {
            paused.push_back(now);
            inForce.clear();
            first = i + 1;
            resumeAt = now + cooldown;
        }
    }
    return paused;
}
