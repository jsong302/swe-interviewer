#include <memory>
#include <string>
#include <vector>

struct Limits {
    long long maxSize;
};

struct Session;

struct Order {
    long long id;
    std::shared_ptr<Session> session;  // replies go back to this client
};

struct Session {
    std::string client;
    std::vector<std::shared_ptr<Order>> orders;
};

class Gateway {
public:
    explicit Gateway(long long maxSize) { setLimits(maxSize); }

    // The order thread calls this for each new order.
    bool accept(std::shared_ptr<Session> session, long long id, long long size) {
        std::shared_ptr<const Limits> limits = limits_;
        if (size > limits->maxSize) return false;
        session->orders.push_back(std::make_shared<Order>(Order{id, session}));
        return true;
    }

    // The risk thread calls this a few times a day.
    void setLimits(long long maxSize) {
        limits_ = std::make_shared<const Limits>(Limits{maxSize});
    }

private:
    std::shared_ptr<const Limits> limits_;
};
