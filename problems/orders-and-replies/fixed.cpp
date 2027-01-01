#include <algorithm>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

struct GatewayError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

class Gateway {
public:
    virtual ~Gateway() = default;
    virtual void send(const std::string& id, long long size) = 0;
    virtual void change(const std::string& id, long long size) = 0;
    virtual void cancel(const std::string& id) = 0;  // throws GatewayError
};

class Screen {
public:
    virtual ~Screen() = default;
    virtual void show(const std::string& text) = 0;
};

inline void logError(const std::string&) {}

enum class Status { sent, open, cancelling };

struct Order {
    long long size = 0;
    Status status = Status::sent;
};

class OrderDesk {
public:
    OrderDesk(Gateway& gateway, Screen& screen) : gateway_(gateway), screen_(screen) {}

    bool place(const std::string& id, long long size) {
        if (stopped_) return false;
        orders_[id] = Order{size};
        gateway_.send(id, size);
        return true;
    }

    bool change(const std::string& id, long long size) {
        const auto found = orders_.find(id);
        if (stopped_ || found == orders_.end() || found->second.status == Status::sent) return false;
        gateway_.change(id, size);
        return true;
    }

    void stop() {
        stopped_ = true;
        showProgress();
    }

    void onTimer() {
        if (stopped_) sendCancels();
    }

    void onAccepted(const std::string& id) { orders_.at(id).status = Status::open; }

    void onFinished(const std::string& id) {
        orders_.erase(id);
        if (stopped_) showProgress();
    }

private:
    static constexpr int cancelsPerTimer = 5;  // the timer runs ten times a second

    void sendCancels() {
        int sent = 0;
        int failed = 0;
        for (auto& [id, order] : orders_) {
            if (sent == cancelsPerTimer) break;
            if (order.status != Status::open) continue;
            try {
                gateway_.cancel(id);
                order.status = Status::cancelling;
                sent++;
            } catch (const GatewayError&) {
                failed++;
            }
        }
        if (failed > 0) logError(std::to_string(failed) + " cancels failed, will try again");
    }

    void showProgress() { screen_.show(orders_.empty() ? "STOPPED" : "STOPPING"); }

    Gateway& gateway_;
    Screen& screen_;
    std::map<std::string, Order> orders_;  // by order id, until they are finished
    bool stopped_ = false;
};

// Everything below only drives the desk with a pretend exchange and screen.
class PretendExchange : public Gateway {
public:
    void send(const std::string&, long long) override {}

    void change(const std::string&, long long) override {}

    void cancel(const std::string& id) override {
        if (failures > 0) {
            failures--;
            throw GatewayError("not connected");
        }
        cancels.push_back(id);
    }

    std::vector<std::string> cancels;
    int failures = 0;
};

class PretendScreen : public Screen {
public:
    void show(const std::string& shown) override { text = shown; }

    std::string text = "TRADING";
};

class DeskScript {
public:
    bool place(const std::string& id, long long size) { return desk_.place(id, size); }

    bool resize(const std::string& id, long long size) { return desk_.change(id, size); }

    void stop() {
        desk_.stop();
    }

    void timer() { desk_.onTimer(); }

    void accepted(const std::string& id) { desk_.onAccepted(id); }

    void finished(const std::string& id) { desk_.onFinished(id); }

    void failCancels(int count) { gateway_.failures = count; }

    std::vector<std::string> cancels() const {
        std::vector<std::string> out = gateway_.cancels;
        std::sort(out.begin(), out.end());
        return out;
    }

    std::string screen() const { return screen_.text; }

private:
    PretendExchange gateway_;
    PretendScreen screen_;
    OrderDesk desk_{gateway_, screen_};
};
