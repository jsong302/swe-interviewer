// stage: 1
// Starts a run on every day and makes it longer, with its total and its worst day at hand.
#include <algorithm>
#include <vector>

std::vector<long long> bestRun(const std::vector<int>& results) {
    const int days = static_cast<int>(results.size());
    if (days == 0) return {};
    long long best = results[0];
    int from = 0, to = 0;
    for (int first = 0; first < days; ++first) {
        long long total = 0;
        int worst = results[first];
        for (int last = first; last < days; ++last) {
            total += results[last];
            worst = std::min(worst, results[last]);
            const long long earned = last == first ? total : std::max(total, total - worst);
            if (earned > best || (earned == best && last - first < to - from)) {
                best = earned;
                from = first;
                to = last;
            }
        }
    }
    return {best, from, to};
}
