#pragma once

#include <algorithm>
#include <vector>

/// What the strategy owned at the start and after every bar.
class History {
public:
    explicit History(long long start) : totals_{start} {}

    void add(long long total) { totals_.push_back(total); }

    /// The most that was ever lost since an earlier high.
    long long deepestFall() const {
        long long highest = totals_.front();
        long long deepest = 0;
        for (const long long total : totals_) {
            highest = std::max(highest, total);
            deepest = std::max(deepest, highest - total);
        }
        return deepest;
    }

private:
    std::vector<long long> totals_;
};
