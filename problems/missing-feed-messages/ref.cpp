#include <algorithm>
#include <iterator>
#include <map>
#include <optional>
#include <utility>
#include <vector>

class FeedTracker {
public:
    using Range = std::pair<long long, long long>;  // first and last, both included

    long long receive(long long first, long long last) {
        handled_.add(first, last);
        return received_.add(first, last);
    }

    long long nextNeeded() const { return received_.firstAbsent(); }

    std::vector<Range> missing() const { return received_.gaps(); }

    std::vector<Range> request(long long maxCount) {
        std::vector<Range> ranges;
        while (maxCount > 0) {
            const auto gap = handled_.firstGap();
            if (!gap) break;
            const auto [first, end] = *gap;
            const long long last = std::min(end, first + maxCount - 1);
            handled_.add(first, last);
            ranges.emplace_back(first, last);
            maxCount -= last - first + 1;
        }
        return ranges;
    }

    void replayLost() { handled_ = received_; }

private:
    /** A set of message numbers, kept as runs that never overlap or touch each other. */
    class Runs {
    public:
        /** Adds first..last and returns how many of them were not there yet. */
        long long add(long long first, long long last) {
            long long fresh = last - first + 1;
            long long start = first;
            long long end = last;
            // Only the run before the packet can begin earlier and still reach it.
            auto run = runs_.lower_bound(first);
            if (run != runs_.begin() && std::prev(run)->second >= first - 1) --run;
            while (run != runs_.end() && run->first <= last + 1) {
                const auto [from, to] = *run;
                fresh -= std::max(0LL, std::min(last, to) - std::max(first, from) + 1);
                start = std::min(start, from);
                end = std::max(end, to);
                run = runs_.erase(run);
            }
            runs_.emplace_hint(run, start, end);
            return fresh;
        }

        long long firstAbsent() const {
            const auto run = runs_.begin();
            return run == runs_.end() || run->first > 1 ? 1 : run->second + 1;
        }

        /** The lowest gap that has a run after it. */
        std::optional<Range> firstGap() const {
            const long long start = firstAbsent();
            const auto next = runs_.upper_bound(start);
            if (next == runs_.end()) return std::nullopt;
            return Range{start, next->first - 1};
        }

        std::vector<Range> gaps() const {
            std::vector<Range> gaps;
            long long start = 1;
            for (const auto& [first, last] : runs_) {
                if (start < first) gaps.emplace_back(start, first - 1);
                start = last + 1;
            }
            return gaps;
        }

    private:
        std::map<long long, long long> runs_;  // first to last
    };

    Runs received_;
    Runs handled_;  // received, or already asked for
};
