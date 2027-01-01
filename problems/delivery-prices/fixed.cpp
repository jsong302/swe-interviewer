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

struct Receipt {
    std::string order;
    std::string text;
};

inline void logWarning(const std::string&) {}

class Store {
public:
    void addOrder(const std::string& order) { paid_[order] = 0; }

    bool hasOrder(const std::string& order) const {
        check();
        return paid_.contains(order);
    }

    /** One transaction: the notice, the payment and the receipt, or nothing if the notice is there already. */
    void record(const Notice& notice, const std::string& receipt) {
        check();
        if (!notices_.insert(notice.id).second) return;
        paid_.at(notice.order) += notice.cents;
        receipts_.push_back({notice.order, receipt});
    }

    long long paid(const std::string& order) const { return paid_.at(order); }

    void setDown(bool down) { down_ = down; }

private:
    void check() const {
        if (down_) throw StoreDown();
    }

    bool down_ = false;
    std::unordered_map<std::string, long long> paid_;  // order -> cents
    std::unordered_set<std::string> notices_;          // a table whose key is the id of the notice
    std::vector<Receipt> receipts_;                    // sent by a separate job
};

class PaymentNotices {
public:
    explicit PaymentNotices(Store& store) : store_(store) {}

    int handle(const Notice& notice) {
        if (!store_.hasOrder(notice.order)) {
            logWarning("notice " + notice.id + ": no order " + notice.order + " yet");
            return 503;  // the card company sends it again
        }
        const std::string receipt = "Order " + notice.order + ": we received " + std::to_string(notice.cents) + " cents.";
        store_.record(notice, receipt);
        return 200;
    }

private:
    Store& store_;
};

class Harness {
public:
    explicit Harness(int copies) : copies_(copies, PaymentNotices(store_)) {}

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
    std::vector<PaymentNotices> copies_;
};
