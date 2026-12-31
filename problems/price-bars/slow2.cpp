// stage: 3
#include <algorithm>
#include <map>
#include <set>
#include <unordered_map>
#include <utility>
#include <vector>

/** Keeps the trades of each slot in order, and goes through the slots of a period. */
class PriceBars {
public:
    PriceBars(long long slotLength, int) : slotLength_(slotLength) {}

    void onTrade(long long id, long long time, long long price, long long size) {
        Slot& slot = slots_[static_cast<int>(time / slotLength_)];
        slot.byTime[{time, arrived_}] = price;
        slot.prices.insert(price);
        slot.volume += size;
        trades_[id] = {time, arrived_++, price, size};
    }

    bool cancel(long long id) {
        const auto found = trades_.find(id);
        if (found == trades_.end()) return false;
        const Trade trade = found->second;
        trades_.erase(found);
        const auto place = slots_.find(static_cast<int>(trade.time / slotLength_));
        Slot& slot = place->second;
        slot.byTime.erase({trade.time, trade.arrived});
        slot.prices.erase(slot.prices.find(trade.price));
        slot.volume -= trade.size;
        if (slot.byTime.empty()) slots_.erase(place);
        return true;
    }

    std::vector<long long> bar(int slot) const { return period(slot, slot); }

    std::vector<long long> period(int first, int last) const {
        std::vector<long long> all;
        const auto end = slots_.upper_bound(last);
        for (auto it = slots_.lower_bound(first); it != end; ++it) {
            const Slot& slot = it->second;
            const long long open = slot.byTime.begin()->second, close = slot.byTime.rbegin()->second;
            const long long low = *slot.prices.begin(), high = *slot.prices.rbegin();
            if (all.empty()) all = {open, high, low, close, 0};
            all[1] = std::max(all[1], high);
            all[2] = std::min(all[2], low);
            all[3] = close;
            all[4] += slot.volume;
        }
        return all;
    }

private:
    struct Trade {
        long long time, arrived, price, size;
    };

    struct Slot {
        std::map<std::pair<long long, long long>, long long> byTime;  // time and order of arrival -> price
        std::multiset<long long> prices;
        long long volume = 0;
    };

    long long slotLength_, arrived_ = 0;
    std::map<int, Slot> slots_;  // only slots with trades
    std::unordered_map<long long, Trade> trades_;
};
