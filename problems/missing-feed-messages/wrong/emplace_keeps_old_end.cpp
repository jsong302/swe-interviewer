// stage: 1
#include <algorithm>
#include <iterator>
#include <map>
#include <utility>
#include <vector>

class FeedTracker {
public:
    long long receive(long long first, long long last) {
        long long fresh = last - first + 1, start = first, end = last;
        auto run = runs_.lower_bound(first);
        if (run != runs_.begin()) {
            const auto [from, to] = *std::prev(run);
            if (to >= first - 1) {  // the packet extends the run before it
                fresh -= std::max(0LL, std::min(last, to) - first + 1);
                start = from;
                end = std::max(end, to);
            }
        }
        while (run != runs_.end() && run->first <= last + 1) {
            fresh -= std::max(0LL, std::min(last, run->second) - run->first + 1);
            end = std::max(end, run->second);
            run = runs_.erase(run);
        }
        runs_.emplace(start, end);
        return fresh;
    }

    long long nextNeeded() const {
        return runs_.empty() || runs_.begin()->first > 1 ? 1 : runs_.begin()->second + 1;
    }

    std::vector<std::pair<long long, long long>> missing() const {
        std::vector<std::pair<long long, long long>> gaps;
        long long start = 1;
        for (const auto& [first, last] : runs_) {
            if (start < first) gaps.emplace_back(start, first - 1);
            start = last + 1;
        }
        return gaps;
    }

private:
    std::map<long long, long long> runs_;
};
