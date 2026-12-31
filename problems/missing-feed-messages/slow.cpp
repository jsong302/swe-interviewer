// stage: 2
#include <algorithm>
#include <unordered_set>
#include <utility>
#include <vector>

class FeedTracker {
public:
    /** One entry per message. */
    long long receive(long long first, long long last) {
        long long fresh = 0;
        for (long long n = first; n <= last; n++) fresh += got_.insert(n).second;
        while (got_.contains(next_)) next_++;
        top_ = std::max(top_, last);
        return fresh;
    }

    long long nextNeeded() const { return next_; }

    std::vector<std::pair<long long, long long>> missing() const {
        std::vector<std::pair<long long, long long>> out;
        for (long long n = next_; n < top_; n++) {
            if (got_.contains(n)) continue;
            if (!out.empty() && out.back().second == n - 1) out.back().second = n;
            else out.emplace_back(n, n);
        }
        return out;
    }

private:
    std::unordered_set<long long> got_;
    long long next_ = 1, top_ = 0;
};
