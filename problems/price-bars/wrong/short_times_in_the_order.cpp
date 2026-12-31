// stage: 2
#include <algorithm>
#include <bit>
#include <optional>
#include <set>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

class PriceBars {
public:
    PriceBars(long long slotLength, int slots)
        : slotLength_(slotLength), leaves_(static_cast<int>(std::bit_ceil(static_cast<unsigned>(slots)))), tree_(2 * leaves_) {}

    void onTrade(long long id, long long time, long long price, long long size) {
        const Trade trade{time, arrived_++, price, size};
        trades_.emplace(id, trade);
        const int number = slotOf(trade);
        Slot& slot = bySlot_[number];
        slot.byTime.insert(trade);
        slot.byPrice.insert(trade);
        slot.volume += size;
        refresh(number);
    }

    bool cancel(long long id) {
        const auto found = trades_.find(id);
        if (found == trades_.end()) return false;
        const Trade trade = found->second;
        trades_.erase(found);
        const int number = slotOf(trade);
        Slot& slot = bySlot_.at(number);
        slot.byTime.erase(trade);
        slot.byPrice.erase(trade);
        slot.volume -= trade.size;
        refresh(number);
        return true;
    }

    std::vector<long long> bar(int slot) const { return asList(tree_[leaves_ + slot]); }

    std::vector<long long> period(int first, int last) const {
        MaybeBar before, after;  // the parts found so far, at the two ends of the period
        for (int left = first + leaves_, right = last + leaves_ + 1; left < right; left /= 2, right /= 2) {
            if (left % 2 == 1) before = joined(before, tree_[left++]);
            if (right % 2 == 1) after = joined(tree_[--right], after);
        }
        return asList(joined(before, after));
    }

private:
    struct Trade {
        long long time, arrived, price, size;
    };

    struct EarlierFirst {
        bool operator()(const Trade& a, const Trade& b) const {
            return std::pair(static_cast<int>(a.time), a.arrived) < std::pair(static_cast<int>(b.time), b.arrived);
        }
    };

    struct LowerFirst {
        bool operator()(const Trade& a, const Trade& b) const {
            return std::tie(a.price, a.arrived) < std::tie(b.price, b.arrived);
        }
    };

    /** The trades of one slot that count, in two orders. */
    struct Slot {
        std::set<Trade, EarlierFirst> byTime;
        std::set<Trade, LowerFirst> byPrice;
        long long volume = 0;
    };

    struct Bar {
        long long open, high, low, close, volume;
    };

    using MaybeBar = std::optional<Bar>;  // empty: a stretch of time without trades

    /** The bar of two stretches of time, where a comes before b. */
    static MaybeBar joined(const MaybeBar& a, const MaybeBar& b) {
        if (!a) return b;
        if (!b) return a;
        return Bar{a->open, std::max(a->high, b->high), std::min(a->low, b->low), b->close, a->volume + b->volume};
    }

    static std::vector<long long> asList(const MaybeBar& bar) {
        if (!bar) return {};
        return {bar->open, bar->high, bar->low, bar->close, bar->volume};
    }

    int slotOf(const Trade& trade) const { return static_cast<int>(trade.time / slotLength_); }

    /** Works out the bar of this slot and every longer bar that contains it. */
    void refresh(int number) {
        const Slot& slot = bySlot_.at(number);
        int node = leaves_ + number;
        tree_[node] = std::nullopt;
        if (!slot.byTime.empty())
            tree_[node] = Bar{slot.byTime.begin()->price, slot.byPrice.rbegin()->price, slot.byPrice.begin()->price,
                              slot.byTime.rbegin()->price, slot.volume};
        while (node > 1) {
            node /= 2;
            tree_[node] = joined(tree_[2 * node], tree_[2 * node + 1]);
        }
    }

    long long slotLength_;
    int leaves_;  // a power of two, so that node 1 is the bar of the whole day
    long long arrived_ = 0;
    std::unordered_map<long long, Trade> trades_;  // id -> every trade that counts
    std::unordered_map<int, Slot> bySlot_;
    std::vector<MaybeBar> tree_;  // node i joins nodes 2i and 2i+1, and slot s is at leaves + s
};
