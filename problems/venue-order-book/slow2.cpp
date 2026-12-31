// stage: 3
#include <map>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class VenueBook {
public:
    void add(long long id, const std::string& firm, const std::string& side, long long price, long long size) {
        orders_[id] = {firm, side, price, size};
        ids_[firm].insert(id);
        levels_[side][rank(side, price)][firm] += size;
    }

    bool cancel(long long id) {
        const auto found = orders_.find(id);
        if (found == orders_.end()) return false;
        const Order order = found->second;
        orders_.erase(found);
        ids_[order.firm].erase(id);
        auto& ladder = levels_[order.side];
        const auto level = ladder.find(rank(order.side, order.price));
        if ((level->second[order.firm] -= order.size) == 0) level->second.erase(order.firm);
        if (level->second.empty()) ladder.erase(level);
        return true;
    }

    int cancelFirm(const std::string& firm) {
        const std::vector<long long> all(ids_[firm].begin(), ids_[firm].end());
        for (const long long id : all) cancel(id);
        return static_cast<int>(all.size());
    }

    std::vector<long long> best(const std::string& side) { return bestWithout(side, ""); }

    std::vector<long long> bestWithout(const std::string& side, const std::string& firm) {
        for (const auto& [key, level] : levels_[side]) {
            long long total = 0;
            for (const auto& [name, size] : level)
                if (name != firm) total += size;
            if (total > 0) return {rank(side, key), total};
        }
        return {};
    }

private:
    struct Order {
        std::string firm, side;
        long long price, size;
    };

    /** Lower is better on both sides. Doing it twice gives the price back. */
    static long long rank(const std::string& side, long long price) { return side == "B" ? -price : price; }

    std::unordered_map<long long, Order> orders_;
    std::unordered_map<std::string, std::unordered_set<long long>> ids_;
    std::unordered_map<std::string, std::map<long long, std::unordered_map<std::string, long long>>> levels_;
};
