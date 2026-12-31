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
        for (Order& order : orders_) {
            if (order.endsAt > now) continue;
            ++ended;
            if (order.renewFor > 0) order.endsAt += order.renewFor;
            else order.id = 0;
        }
        std::erase_if(orders_, [](const Order& order) { return order.id == 0; });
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
