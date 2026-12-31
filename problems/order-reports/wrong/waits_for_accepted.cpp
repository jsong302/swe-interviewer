// stage: 2
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

/** Keeps the facts that have arrived. Every answer is worked out from them, so their order does not matter. */
class OrderReports {
public:
    void accepted(long long id, long long size) { sizes_[id] = size; }

    void filled(long long id, long long trade, long long size) {
        if (sizes_.contains(newest(id)) && trades_.insert(trade).second) filled_[newest(id)] += size;
    }

    void cancelled(long long id) { cancelled_.insert(newest(id)); }

    void replaced(long long oldId, long long newId, long long newSize) {
        if (newer_.contains(oldId)) return;  // a repeated report
        sizes_[newId] = newSize;
        const long long last = newest(newId);
        newer_[oldId] = last;
        filled_[last] += filledOf(oldId);
        filled_.erase(oldId);
        if (cancelled_.contains(oldId)) cancelled_.insert(last);
    }

    std::string status(long long id) {
        const long long last = newest(id);
        const auto size = sizes_.find(last);
        if (size == sizes_.end()) return "unknown";
        const long long filled = filledOf(last);
        if (filled >= size->second) return "filled";
        if (cancelled_.contains(last)) return "cancelled";
        return filled > 0 ? "part filled" : "open";
    }

    std::vector<long long> amounts(long long id) {
        const long long last = newest(id);
        const long long filled = filledOf(last);
        const std::string now = status(last);
        const bool isOpen = now == "open" || now == "part filled";
        return {filled, isOpen ? sizes_.at(last) - filled : 0};
    }

private:
    long long filledOf(long long last) const {
        const auto found = filled_.find(last);
        return found == filled_.end() ? 0 : found->second;
    }

    /** The newest known id of the order. Every id on the way then points straight to it. */
    long long newest(long long id) {
        long long last = id;
        for (auto next = newer_.find(last); next != newer_.end(); next = newer_.find(last)) last = next->second;
        while (id != last) id = std::exchange(newer_[id], last);
        return last;
    }

    std::unordered_map<long long, long long> sizes_;   // id -> the size that was reported with this id
    std::unordered_map<long long, long long> newer_;   // replaced id -> an id that came later for the same order
    std::unordered_map<long long, long long> filled_;  // newest id of an order -> everything it traded
    std::unordered_set<long long> cancelled_;          // newest ids of cancelled orders
    std::unordered_set<long long> trades_;             // numbers of the trades already counted
};
