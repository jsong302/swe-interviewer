// stage: 3
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class OrderReports {
public:
    void accepted(long long id, long long size) { sizes_[id] = size; }

    void filled(long long id, long long trade, long long size) {
        if (trades_.insert(trade).second) filled_[newest(id)] += size;
    }

    void cancelled(long long id) { cancelled_.insert(newest(id)); }

    void replaced(long long oldId, long long newId, long long newSize) {
        if (!newer_.emplace(oldId, newId).second) return;
        sizes_[newId] = newSize;
        const long long last = newest(newId);
        filled_[last] += filled_[oldId];
        filled_.erase(oldId);
        if (cancelled_.count(oldId)) cancelled_.insert(last);
    }

    std::string status(long long id) {
        const long long last = newest(id);
        if (!sizes_.count(last)) return "unknown";
        const long long filled = filled_[last];
        if (filled >= sizes_[last]) return "filled";
        if (cancelled_.count(last)) return "cancelled";
        return filled > 0 ? "part filled" : "open";
    }

    std::vector<long long> amounts(long long id) {
        const long long last = newest(id);
        const std::string now = status(last);
        const bool open = now == "open" || now == "part filled";
        return {filled_[last], open ? sizes_[last] - filled_[last] : 0};
    }

private:
    long long newest(long long id) const {
        for (auto next = newer_.find(id); next != newer_.end(); next = newer_.find(id)) id = next->second;
        return id;
    }

    std::unordered_map<long long, long long> sizes_, newer_, filled_;
    std::unordered_set<long long> cancelled_, trades_;
};
