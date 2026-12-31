// stage: 1
#include <utility>
#include <vector>

class RestingOrders {
public:
    void add(int id, int endsAt, int renewFor) { orders_.push_back({id, endsAt, renewFor}); }

    // Returns how many orders ended.
    int expire(int now) {
        std::vector<Order> renewed;
        for (const Order& order : orders_) {
            if (order.endsAt <= now && order.renewFor > 0) {
                renewed.push_back({order.id, order.endsAt + order.renewFor, order.renewFor});
            }
        }
        const auto ended = std::erase_if(orders_, [now](const Order& order) { return order.endsAt <= now; });
        orders_.insert(orders_.end(), renewed.begin(), renewed.end());
        return static_cast<int>(ended - renewed.size());
    }

    // One pair for each order in the list, from first to last: its id and when it ends.
    std::vector<std::pair<int, int>> list() const {
        std::vector<std::pair<int, int>> all;
        for (const Order& order : orders_) all.emplace_back(order.id, order.endsAt);
        return all;
    }

private:
    struct Order {
        int id;
        int endsAt;
        int renewFor;
    };
    std::vector<Order> orders_;
};
