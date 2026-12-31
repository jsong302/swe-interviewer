#pragma once

#include <optional>

/// When an item exists: from its start until just before its end.
class Lifetime {
public:
    explicit Lifetime(long long start) : start_(start) {}

    void endAt(std::optional<long long> time) { end_ = time; }

    bool covers(long long time) const { return start_ <= time && (!end_ || time < *end_); }

private:
    long long start_;
    std::optional<long long> end_;
};
