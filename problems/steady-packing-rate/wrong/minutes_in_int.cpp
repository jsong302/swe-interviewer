// stage: 1
// Counts the minutes in int, although a deadline may be far beyond it.
#include <algorithm>
#include <cstddef>
#include <numeric>
#include <vector>

int lowestRate(const std::vector<int>& sizes, const std::vector<long long>& arrivals, long long deadline) {
    const auto inTime = [&](long long rate) {
        int now = 0;  // minutes that have passed
        for (std::size_t i = 0; i < sizes.size(); ++i)
            now = std::max<long long>(now, arrivals[i]) + (sizes[i] + rate - 1) / rate;  // rounded up
        return now <= deadline;
    };

    int high = *std::max_element(sizes.begin(), sizes.end());  // one minute for each batch, so a higher rate gains nothing
    if (!inTime(high)) return -1;
    int low = 1;  // the answer is between low and high, and high is always in time
    while (low < high) {
        const int middle = std::midpoint(low, high);
        if (inTime(middle))
            high = middle;
        else
            low = middle + 1;
    }
    return high;
}
