#include <deque>
#include <string>
#include <unordered_map>

/** What we know about our orders from the messages of the exchange. */
class OrderTracker {
public:
    void send(const std::string& id, long long size) { orders_[id] = Order{size, size}; }

    void accepted(const std::string& id) { orders_.at(id).accepted = true; }

    void filled(const std::string& id, long long qty) { orders_.at(id).traded += qty; }

    bool askChange(const std::string& id, long long size) {
        Order& order = orders_.at(id);
        if (!order.canAsk()) return false;
        order.requests.push_back({false, size - order.asked});
        order.asked = size;
        return true;
    }

    bool askCancel(const std::string& id) {
        Order& order = orders_.at(id);
        if (!order.canAsk()) return false;
        order.requests.push_back({true, 0});
        return true;
    }

    void confirmed(const std::string& id) {
        Order& order = orders_.at(id);
        if (order.requests.empty()) return;
        const Request request = order.requests.front();
        order.requests.pop_front();
        if (request.cancel) {
            order.cancelled = true;
        } else {
            order.size += request.change;
        }
    }

    void refused(const std::string& id) {
        Order& order = orders_.at(id);
        if (!order.requests.empty()) order.requests.pop_front();
    }

    long long openQty(const std::string& id) const {
        const Order& order = orders_.at(id);
        return order.done() ? 0 : order.size - order.traded;
    }

    std::string status(const std::string& id) const {
        const Order& order = orders_.at(id);
        if (order.done()) return "done";
        if (!order.accepted) return "sent";
        if (!order.requests.empty()) return order.requests.back().cancel ? "cancel requested" : "change requested";
        return order.traded > 0 ? "part filled" : "open";
    }

private:
    /** Asks the exchange to change the size by some amount, or to cancel. */
    struct Request {
        bool cancel;
        long long change;
    };

    struct Order {
        long long size = 0;
        long long asked = 0;  // the size with all requests so far
        long long traded = 0;
        bool accepted = false;
        bool cancelled = false;
        std::deque<Request> requests{};  // not answered yet, oldest first

        bool done() const { return cancelled || traded >= size; }

        bool canAsk() const { return accepted && !done() && (requests.empty() || !requests.back().cancel); }
    };

    std::unordered_map<std::string, Order> orders_;
};
