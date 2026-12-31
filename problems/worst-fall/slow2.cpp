// stage: 3
#include <algorithm>
#include <map>
#include <vector>

/** Sums up each second, and goes through the whole second again after a correction. */
class PriceHistory {
public:
    void onTrade(long long id, int second, long long price) {
        where_.emplace(id, Place{second, nextPlace_});
        trades_[second].emplace(nextPlace_++, price);
        climb(second, join(tree_[kSize + second], {price, price, 0}));
    }

    long long worstFall(int start, int end) const {
        Block before, after;
        for (int i = start + kSize, j = end + kSize + 1; i < j; i /= 2, j /= 2) {
            if (i % 2 == 1) before = join(before, tree_[i++]);
            if (j % 2 == 1) after = join(tree_[--j], after);
        }
        return join(before, after).fall;
    }

    bool correct(long long id, long long price) {
        const auto found = where_.find(id);
        if (found == where_.end()) return false;
        const auto [second, place] = found->second;
        trades_[second][place] = price;
        again(second);
        return true;
    }

    bool cancel(long long id) {
        const auto found = where_.find(id);
        if (found == where_.end()) return false;
        const auto [second, place] = found->second;
        where_.erase(found);
        trades_[second].erase(place);
        again(second);
        return true;
    }

private:
    static constexpr int kSize = 1 << 17;
    static constexpr long long kFar = 1LL << 60;

    struct Block {
        long long high = -kFar, low = kFar, fall = 0;
    };
    struct Place {
        int second;
        long long number;
    };

    static Block join(const Block& a, const Block& b) {
        return {std::max(a.high, b.high), std::min(a.low, b.low), std::max({a.fall, b.fall, a.high - b.low})};
    }

    void again(int second) {
        Block all;
        for (const auto& [place, price] : trades_[second]) all = join(all, {price, price, 0});
        climb(second, all);
    }

    void climb(int second, const Block& block) {
        int i = kSize + second;
        tree_[i] = block;
        while (i > 1) {
            i /= 2;
            tree_[i] = join(tree_[2 * i], tree_[2 * i + 1]);
        }
    }

    std::map<long long, Place> where_;
    std::map<int, std::map<long long, long long>> trades_;  // second, then arrival order
    std::vector<Block> tree_ = std::vector<Block>(2 * kSize);
    long long nextPlace_ = 0;
};
