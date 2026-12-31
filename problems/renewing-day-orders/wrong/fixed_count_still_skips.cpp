// stage: 1
#include <cstddef>
#include <utility>
#include <vector>

class RestingOrders {
public:
    void add(int id, int endsAt, int renewFor) { orders_.push_back({id, endsAt, renewFor}); }

    // Returns how many orders ended.
    int expire(int now) {
        int ended = 0;
        const std::size_t count = orders_.size();
        for (std::size_t i = 0; i < count && i < orders_.size(); ++i) {
            if (orders_[i].endsAt > now) continue;
            const Order order = orders_[i];
            if (order.renewFor > 0) orders_.push_back({order.id, order.endsAt + order.renewFor, order.renewFor});
            orders_.erase(orders_.begin() + static_cast<std::ptrdiff_t>(i));
            ++ended;
        }
        return ended;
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
