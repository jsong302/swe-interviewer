#include <algorithm>
#include <cstddef>
#include <unordered_map>
#include <vector>

class PriceHistory {
public:
    void onTrade(long long id, int second, long long price) {
        place_.emplace(id, seconds_.size());
        seconds_.push_back(second);
        Block block = Block::of(price);
        for (std::size_t k = 0;; k++) {
            if (k == levels_.size()) levels_.emplace_back();
            auto& level = levels_[k];
            level.push_back(block);
            if (level.size() % 2 == 1) return;
            block = level[level.size() - 2].then(level.back());
        }
    }

    long long worstFall(int start, int end) const {
        const auto from = std::lower_bound(seconds_.begin(), seconds_.end(), start);
        const auto to = std::upper_bound(from, seconds_.end(), end);
        auto left = static_cast<std::size_t>(from - seconds_.begin());
        auto right = static_cast<std::size_t>(to - seconds_.begin());
        Block before, after;
        // Take blocks from both ends of [left, right), moving to larger blocks each time.
        for (std::size_t k = 0; left < right; k++) {
            const auto& level = levels_[k];
            if (left % 2 == 1) before = before.then(level[left++]);
            if (right % 2 == 1) after = level[--right].then(after);
            left /= 2;
            right /= 2;
        }
        return before.then(after).fall;
    }

    bool correct(long long id, long long price) {
        const auto found = place_.find(id);
        if (found == place_.end()) return false;
        replace(found->second, Block::of(price));
        return true;
    }

    bool cancel(long long id) {
        const auto found = place_.find(id);
        if (found == place_.end()) return false;
        replace(found->second, Block{});
        place_.erase(found);
        return true;
    }

private:
    /** What we keep about a run of consecutive trades. By default, a run without any trades. */
    struct Block {
        static constexpr long long kFar = 1LL << 60;  // beyond any price, and kFar + kFar still fits

        long long high = -kFar;
        long long low = kFar;
        long long fall = 0;

        static Block of(long long price) { return {price, price, 0}; }

        Block then(const Block& later) const {
            return {std::max(high, later.high), std::min(low, later.low),
                    std::max({fall, later.fall, high - later.low})};
        }
    };

    void replace(std::size_t i, const Block& block) {
        levels_[0][i] = block;
        for (std::size_t k = 1; k < levels_.size(); k++) {
            i /= 2;
            if (i >= levels_[k].size()) return;
            const auto& below = levels_[k - 1];
            levels_[k][i] = below[2 * i].then(below[2 * i + 1]);
        }
    }

    std::vector<int> seconds_;                          // of each trade, never decreasing
    std::unordered_map<long long, std::size_t> place_;  // trade id to position in arrival order
    // levels_[k][i] sums up the 2^k trades from i * 2^k on. Only full blocks are stored.
    std::vector<std::vector<Block>> levels_;
};
