// stage: 2
#include <algorithm>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class VenueBook {
public:
    void add(long long id, const std::string& firm, const std::string& side, long long price, long long size) {
        orders_[id] = {firm, side, price, size};
        ids_[firm].insert(id);
        levels_[side][price] += size;
    }

    bool cancel(long long id) {
        const auto found = orders_.find(id);
        if (found == orders_.end()) return false;
        const Order order = found->second;
        orders_.erase(found);
        ids_[order.firm].erase(id);
        auto& level = levels_[order.side];
        if ((level[order.price] -= order.size) == 0) level.erase(order.price);
        return true;
    }

    int cancelFirm(const std::string& firm) {
        const std::vector<long long> all(ids_[firm].begin(), ids_[firm].end());
        for (const long long id : all) cancel(id);
        return static_cast<int>(all.size());
    }

    std::vector<long long> best(const std::string& side) {
        const auto& level = levels_[side];
        if (level.empty()) return {};
        const auto found = std::max_element(level.begin(), level.end(), [&](const auto& a, const auto& b) {
            return side == "B" ? a.first < b.first : a.first > b.first;
        });
        return {found->first, found->second};
    }

private:
    struct Order {
        std::string firm, side;
        long long price, size;
    };

    std::unordered_map<long long, Order> orders_;
    std::unordered_map<std::string, std::unordered_set<long long>> ids_;
    std::unordered_map<std::string, std::unordered_map<long long, long long>> levels_;  // side, then price
};
