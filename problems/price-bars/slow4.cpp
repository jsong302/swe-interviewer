// stage: 3
#include <algorithm>
#include <cstddef>
#include <map>
#include <optional>
#include <set>
#include <unordered_map>
#include <utility>
#include <vector>

/** Prepares bars for stretches of doubling length, and builds all of them again when a trade has changed something. */
class PriceBars {
public:
    PriceBars(long long slotLength, int slots) : slotLength_(slotLength), slots_(slots) {
        while (leaves_ < slots) leaves_ *= 2;
        tree_.resize(2 * leaves_);
    }

    void onTrade(long long id, long long time, long long price, long long size) {
        Slot& slot = slots_[time / slotLength_];
        slot.byTime[{time, arrived_}] = price;
        slot.prices.insert(price);
        slot.volume += size;
        trades_[id] = {time, arrived_++, price, size};
        changed_ = true;
    }

    bool cancel(long long id) {
        const auto found = trades_.find(id);
        if (found == trades_.end()) return false;
        const Trade trade = found->second;
        trades_.erase(found);
        Slot& slot = slots_[trade.time / slotLength_];
        slot.byTime.erase({trade.time, trade.arrived});
        slot.prices.erase(slot.prices.find(trade.price));
        slot.volume -= trade.size;
        return changed_ = true;
    }

    std::vector<long long> bar(int slot) { return period(slot, slot); }

    std::vector<long long> period(int first, int last) {
        if (changed_) build();
        std::optional<Bar> before, after;
        for (int left = first + leaves_, right = last + leaves_ + 1; left < right; left /= 2, right /= 2) {
            if (left % 2 == 1) before = joined(before, tree_[left++]);
            if (right % 2 == 1) after = joined(tree_[--right], after);
        }
        const auto all = joined(before, after);
        if (!all) return {};
        return {all->open, all->high, all->low, all->close, all->volume};
    }

private:
    struct Trade {
        long long time, arrived, price, size;
    };

    struct Slot {
        std::map<std::pair<long long, long long>, long long> byTime;
        std::multiset<long long> prices;
        long long volume = 0;
    };

    struct Bar {
        long long open, high, low, close, volume;
    };

    static std::optional<Bar> joined(const std::optional<Bar>& a, const std::optional<Bar>& b) {
        if (!a) return b;
        if (!b) return a;
        return Bar{a->open, std::max(a->high, b->high), std::min(a->low, b->low), b->close, a->volume + b->volume};
    }

    void build() {
        for (std::size_t i = 0; i < slots_.size(); ++i) {
            const Slot& slot = slots_[i];
            auto& bar = tree_[leaves_ + i];
            bar.reset();
            if (!slot.byTime.empty())
                bar = Bar{slot.byTime.begin()->second, *slot.prices.rbegin(), *slot.prices.begin(), slot.byTime.rbegin()->second, slot.volume};
        }
        for (int node = leaves_ - 1; node > 0; --node) tree_[node] = joined(tree_[2 * node], tree_[2 * node + 1]);
        changed_ = false;
    }

    long long slotLength_, arrived_ = 0;
    std::vector<Slot> slots_;
    int leaves_ = 1;
    bool changed_ = false;
    std::vector<std::optional<Bar>> tree_;
    std::unordered_map<long long, Trade> trades_;
};
