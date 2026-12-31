// stage: 1
#include <array>
#include <deque>
#include <optional>
#include <type_traits>
#include <utility>
#include <vector>

// Given: the pool. Leave this part as it is.
class OrderPool;

struct Order {
    int id;
    OrderPool& pool;
    bool out = true;
};

class OrderPool {
public:
    Order* borrow(int id) {
        ++out_;
        return &orders_.emplace_back(Order{id, *this});
    }
    // The order must be out. Giving it back a second time counts as a fault.
    void giveBack(Order* order) {
        if (order->out) --out_;
        else ++faults_;
        order->out = false;
    }
    int out() const { return out_; }  // orders that are not back yet
    int faults() const { return faults_; }

private:
    std::deque<Order> orders_;
    int out_ = 0;
    int faults_ = 0;
};

class OrderOwner {
public:
    OrderOwner() = default;
    explicit OrderOwner(Order* order) : order_(order) {}
    ~OrderOwner() { reset(); }

    OrderOwner(const OrderOwner& other) : order_(other.order_) {}
    OrderOwner& operator=(const OrderOwner&) = delete;

    OrderOwner(OrderOwner&& other) noexcept : order_(std::exchange(other.order_, nullptr)) {}
    OrderOwner& operator=(OrderOwner&& other) noexcept {
        if (this != &other) {
            reset();
            order_ = std::exchange(other.order_, nullptr);
        }
        return *this;
    }

    Order* get() const { return order_; }

private:
    void reset() {
        if (Order* order = std::exchange(order_, nullptr)) order->pool.giveBack(order);
    }

    Order* order_ = nullptr;
};

// Given: the tests call this class. It keeps three boxes, and each box is one OrderOwner.
class OwnerTest {
public:
    int borrow(int box, int id) { boxes_.at(box) = OrderOwner(pool_.borrow(id)); return pool_.out(); }
    int hand(int from, int to) { boxes_.at(to) = std::move(boxes_.at(from)); return pool_.out(); }
    std::vector<std::optional<int>> handNew(int from) {
        const OrderOwner owner(std::move(boxes_.at(from)));
        return {idIn(owner), idIn(boxes_.at(from)), pool_.out()};
    }
    int finish(int from) {
        { const OrderOwner last(std::move(boxes_.at(from))); }
        return pool_.out();
    }
    std::vector<std::optional<int>> ids() const {
        std::vector<std::optional<int>> all;
        for (const OrderOwner& box : boxes_) all.push_back(idIn(box));
        return all;
    }
    int faults() const { return pool_.faults(); }
    bool copies() const {
        return std::is_copy_constructible_v<OrderOwner> || std::is_constructible_v<OrderOwner, OrderOwner&> ||
               std::is_copy_assignable_v<OrderOwner> || std::is_assignable_v<OrderOwner&, OrderOwner&>;
    }

private:
    static std::optional<int> idIn(const OrderOwner& box) { return box.get() ? std::optional(box.get()->id) : std::nullopt; }

    OrderPool pool_;
    std::array<OrderOwner, 3> boxes_;
};
