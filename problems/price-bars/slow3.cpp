// stage: 2
#include <algorithm>
#include <cstddef>
#include <tuple>
#include <unordered_map>
#include <vector>

/** Keeps the bar of each slot, and looks through the slot when a trade at one of its ends is cancelled. */
class PriceBars {
public:
    PriceBars(long long slotLength, int) : slotLength_(slotLength) {}

    void onTrade(long long id, long long time, long long price, long long size) {
        Slot& slot = slots_[static_cast<int>(time / slotLength_)];
        slot.trades.push_back({id, time, arrived_++, price, size});
        times_[id] = time;
        slot.volume += size;
        consider(slot, slot.trades.back());
    }

    bool cancel(long long id) {
        const auto found = times_.find(id);
        if (found == times_.end()) return false;
        Slot& slot = slots_[static_cast<int>(found->second / slotLength_)];
        times_.erase(found);
        const auto place = std::find_if(slot.trades.begin(), slot.trades.end(), [id](const Trade& t) { return t.id == id; });
        const Trade gone = *place;
        *place = slot.trades.back();
        slot.trades.pop_back();
        slot.volume -= gone.size;
        if (gone.arrived == slot.open.arrived || gone.arrived == slot.close.arrived || gone.price == slot.high || gone.price == slot.low) {
            slot.any = false;
            for (const Trade& trade : slot.trades) consider(slot, trade);
        }
        return true;
    }

    std::vector<long long> bar(int number) {
        const Slot& slot = slots_[number];
        if (slot.trades.empty()) return {};
        return {slot.open.price, slot.high, slot.low, slot.close.price, slot.volume};
    }

private:
    struct Trade {
        long long id, time, arrived, price, size;
    };

    struct Slot {
        std::vector<Trade> trades;
        Trade open{}, close{};
        long long high = 0, low = 0, volume = 0;
        bool any = false;
    };

    static bool isEarlier(const Trade& a, const Trade& b) {
        return std::tie(a.time, a.arrived) < std::tie(b.time, b.arrived);
    }

    static void consider(Slot& slot, const Trade& trade) {
        if (!slot.any || isEarlier(trade, slot.open)) slot.open = trade;
        if (!slot.any || isEarlier(slot.close, trade)) slot.close = trade;
        slot.high = slot.any ? std::max(slot.high, trade.price) : trade.price;
        slot.low = slot.any ? std::min(slot.low, trade.price) : trade.price;
        slot.any = true;
    }

    long long slotLength_, arrived_ = 0;
    std::unordered_map<int, Slot> slots_;
    std::unordered_map<long long, long long> times_;  // id -> time
};
