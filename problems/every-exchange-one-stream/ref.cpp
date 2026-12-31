#include <algorithm>
#include <array>
#include <compare>
#include <cstddef>
#include <functional>
#include <queue>
#include <unordered_map>
#include <vector>

namespace {

struct Key {  // a place in time order
    long long sent;
    int exchange, number;
    auto operator<=>(const Key&) const = default;
};

// What has arrived from one exchange, and the earliest message that it could still deliver.
class Exchange {
public:
    explicit Exchange(int index) : toCome_{0, index, 1} {}

    const Key& earliestToCome() const { return toCome_; }

    // Returns whether the message is new.
    bool receive(int line, int number, long long sent) {
        delivered_[line] = number;
        const bool isNew = number >= toCome_.number && early_.emplace(number, sent).second;

        const int passedByBoth = std::min(delivered_[0], delivered_[1]);
        for (;; ++toCome_.number) {
            if (const auto arrived = early_.find(toCome_.number); arrived != early_.end()) {
                toCome_.sent = arrived->second;
                early_.erase(arrived);
            } else if (toCome_.number > passedByBoth) {
                return isNew;  // this one neither arrived nor was lost
            }
        }
    }

private:
    std::array<int, 2> delivered_{};              // the highest number from each line
    std::unordered_map<int, long long> early_;    // number -> sent, for messages after a missing one
    Key toCome_;
};

}  // namespace

std::vector<std::array<int, 3>> merge(int exchanges, const std::vector<std::array<long long, 4>>& arrivals) {
    std::vector<Exchange> sources;
    for (int i = 0; i < exchanges; ++i) sources.emplace_back(i);

    std::priority_queue<Key, std::vector<Key>, std::greater<>> waiting;
    std::vector<std::array<int, 3>> stream;
    for (std::size_t step = 0; step < arrivals.size(); ++step) {
        const int exchange = static_cast<int>(arrivals[step][0]);
        const int line = static_cast<int>(arrivals[step][1]);
        const int number = static_cast<int>(arrivals[step][2]);
        const long long sent = arrivals[step][3];
        if (sources[exchange].receive(line, number, sent)) waiting.push({sent, exchange, number});

        const bool isLast = step + 1 == arrivals.size();
        const Key limit = std::min_element(sources.begin(), sources.end(), [](const Exchange& a, const Exchange& b) {
                              return a.earliestToCome() < b.earliestToCome();
                          })->earliestToCome();
        while (!waiting.empty() && (isLast || waiting.top() < limit)) {
            stream.push_back({waiting.top().exchange, waiting.top().number, static_cast<int>(step)});
            waiting.pop();
        }
    }
    return stream;
}
