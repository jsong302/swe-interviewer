#include <cstddef>
#include <list>
#include <utility>
#include <vector>

class RestingOrders {
public:
    void add(int id, int endsAt, int renewFor) { orders_.push_back({id, endsAt, renewFor}); }

    // Returns how many orders ended.
    int expire(int now) {
        std::list<Order> left(orders_.begin(), orders_.end());
        int ended = 0;
        auto at = left.begin();
        for (std::size_t todo = orders_.size(); todo > 0; --todo) {
            if (at->endsAt > now) {
                ++at;
                continue;
            }
            if (at->renewFor > 0) left.push_back({at->id, at->endsAt + at->renewFor, at->renewFor});
            at = left.erase(at);
            ++ended;
        }
        orders_.assign(left.begin(), left.end());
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
