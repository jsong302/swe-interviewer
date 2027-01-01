#pragma once

#include <algorithm>

/// What the strategy owned at the start and after every bar.
class History {
public:
    explicit History(long long start) : highest_(start) {}

    void add(long long total) {
        highest_ = std::max(highest_, total);
        deepest_ = std::max(deepest_, highest_ - total);
    }

    /// The most that was ever lost since an earlier high.
    long long deepestFall() const { return deepest_; }

private:
    long long highest_;
    long long deepest_ = 0;
};
