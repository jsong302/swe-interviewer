#include <exception>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

struct StoreDown : std::exception {};

struct Notice {
    std::string id;
    std::string order;
    long long cents;
};

inline void logWarning(const std::string&) {}

class Store {
public:
    void addOrder(const std::string& order) { paid_[order] = 0; }

    bool hasOrder(const std::string& order) const {
        check();
        return paid_.contains(order);
    }

    void addPayment(const std::string& order, long long cents) {
        check();
        paid_.at(order) += cents;
    }

    std::string email(const std::string& order) const {
        check();
        return order + "@shop.example";
    }

    long long paid(const std::string& order) const { return paid_.at(order); }

    void setDown(bool down) { down_ = down; }

private:
    void check() const {
        if (down_) throw StoreDown();
    }

    bool down_ = false;
    std::unordered_map<std::string, long long> paid_;  // order -> cents
};

class Mailer {
public:
    void send(const std::string&, const std::string&) {}
};

class PaymentNotices {
public:
    PaymentNotices(Store& store, Mailer& mailer) : store_(store), mailer_(mailer) {}

    int handle(const Notice& notice) {
        if (!known_.insert(notice.id).second) return 200;
        if (!store_.hasOrder(notice.order)) {
            logWarning("notice " + notice.id + ": no order " + notice.order);
            return 200;
        }
        store_.addPayment(notice.order, notice.cents);
        const std::string receipt = "Order " + notice.order + ": we received " + std::to_string(notice.cents) + " cents.";
        mailer_.send(store_.email(notice.order), receipt);
        return 200;
    }

private:
    Store& store_;
    Mailer& mailer_;
    std::unordered_set<std::string> known_;
};

class Harness {
public:
    explicit Harness(int copies) : copies_(copies, PaymentNotices(store_, mailer_)) {}

    void order(const std::string& id) { store_.addOrder(id); }

    void storeDown(bool down) { store_.setDown(down); }

    /** Whether the card company takes the notice as delivered. */
    bool notice(int copy, const std::string& id, const std::string& order, long long cents) {
        try {
            return copies_.at(copy).handle({id, order, cents}) == 200;
        } catch (const StoreDown&) {
            return false;
        }
    }

    long long paid(const std::string& order) const { return store_.paid(order); }

private:
    Store store_;
    Mailer mailer_;
    std::vector<PaymentNotices> copies_;
};
