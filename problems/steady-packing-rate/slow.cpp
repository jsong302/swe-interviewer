// stage: 1
// Starts at the lowest rate that could be enough if no time were lost, and goes up by one.
#include <algorithm>
#include <cstddef>
#include <numeric>
#include <vector>

int lowestRate(const std::vector<int>& sizes, const std::vector<long long>& arrivals, long long deadline) {
    const long long parts = std::accumulate(sizes.begin(), sizes.end(), 0LL);
    const long long largest = *std::max_element(sizes.begin(), sizes.end());
    for (long long rate = std::max(1LL, (parts + deadline - 1) / deadline); rate <= largest; ++rate) {
        long long now = 0;
        for (std::size_t i = 0; i < sizes.size(); ++i) now = std::max(now, arrivals[i]) + (sizes[i] + rate - 1) / rate;
        if (now <= deadline) return static_cast<int>(rate);
    }
    return -1;
}
