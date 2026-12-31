// stage: 1
#include <algorithm>
#include <cstddef>
#include <numeric>
#include <vector>

int lowestRate(const std::vector<int>& sizes, const std::vector<long long>& arrivals, long long deadline) {
    const auto inTime = [&](long long rate) {
        long long now = 0;
        for (std::size_t i = 0; i < sizes.size(); ++i) now = std::max(now, arrivals[i]) + (sizes[i] + rate - 1) / rate;
        return now < deadline;
    };
    int low = 1, high = *std::max_element(sizes.begin(), sizes.end());
    if (!inTime(high)) return -1;
    while (low < high) {
        const int middle = std::midpoint(low, high);
        if (inTime(middle))
            high = middle;
        else
            low = middle + 1;
    }
    return high;
}
