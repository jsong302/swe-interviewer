#pragma once

#include <functional>
#include <map>
#include <optional>

/// When an item exists: from its start until just before its end.
class Lifetime {
public:
    Lifetime(long long start, int version) : start_(start), ends_{{version, std::nullopt}} {}

    void endAt(std::optional<long long> time, int version) { ends_[version] = time; }

    bool covers(long long time) const { return isInside(time, ends_.begin()->second); }

    /// What `covers` said at that version, which is no for an item not added yet.
    bool covered(long long time, int version) const {
        const auto known = ends_.lower_bound(version);
        return known != ends_.end() && isInside(time, known->second);
    }

private:
    bool isInside(long long time, std::optional<long long> end) const { return start_ <= time && (!end || time < *end); }

    long long start_;
    std::map<int, std::optional<long long>, std::greater<>> ends_;  // by version, latest first
};
