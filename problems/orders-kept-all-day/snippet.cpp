#include <cstddef>
#include <utility>
#include <vector>

struct Fill {
    long long price;
    long long size;
};

class Order {
public:
    explicit Order(long long id) : id_(id) {}
    Order(const Order& other) : id_(other.id_), fills_(other.fills_) {}
    Order(Order&& other) : id_(std::exchange(other.id_, 0)), fills_(std::move(other.fills_)) {}

    void addFill(Fill fill) { fills_.push_back(fill); }
    long long id() const { return id_; }

private:
    long long id_;
    std::vector<Fill> fills_;
};

class DayOrders {
public:
    Order& add(long long id) {
        orders_.emplace_back(id);
        return orders_.back();
    }
    std::size_t size() const { return orders_.size(); }

private:
    std::vector<Order> orders_;  // every order of the day, kept until the close
};
