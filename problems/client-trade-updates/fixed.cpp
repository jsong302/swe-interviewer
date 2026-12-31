#include <algorithm>
#include <cstddef>
#include <random>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

struct GatewayError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

struct Refused : GatewayError {
    Refused() : GatewayError("refused") {}
};

struct Busy : GatewayError {
    Busy() : GatewayError("busy") {}
};

struct NoReply : GatewayError {
    NoReply() : GatewayError("no reply") {}
};

struct Order {
    long long goodUntil;
};

class Gateway {
public:
    virtual ~Gateway() = default;
    virtual void send(long long id, const Order& order) = 0;
};

class Clock {
public:
    virtual ~Clock() = default;
    virtual long long now() const = 0;
    virtual void sleep(long long ms) = 0;
};

enum class Status { ACCEPTED, REJECTED, UNKNOWN };

inline void logWarning(const std::string&) {}

class OrderSender {
public:
    OrderSender(Gateway& gateway, Clock& clock) : gateway_(gateway), clock_(clock) {}

    Status submit(const Order& order) {
        const long long id = newId();  // one id for all attempts, so the venue can drop repeats
        bool mayBeLive = false;
        long long delayMs = 10;
        for (int attempt = 1; attempt <= kMaxAttempts; attempt++) {
            if (attempt > 1) {
                clock_.sleep(spread(delayMs));
                delayMs *= 2;
            }
            if (clock_.now() >= order.goodUntil) break;
            try {
                gateway_.send(id, order);
                return Status::ACCEPTED;
            } catch (const Refused&) {
                return Status::REJECTED;
            } catch (const NoReply& e) {
                logWarning("send failed, attempt " + std::to_string(attempt) + ": " + e.what());
                mayBeLive = true;
            } catch (const Busy& e) {
                logWarning("send failed, attempt " + std::to_string(attempt) + ": " + e.what());
            }
        }
        return mayBeLive ? Status::UNKNOWN : Status::REJECTED;
    }

private:
    long long newId() { return ++lastId_; }

    /** Between half and one and a half times the delay, so that senders do not all come back together. */
    long long spread(long long delayMs) {
        return std::uniform_int_distribution<long long>(delayMs / 2, delayMs * 3 / 2)(random_);
    }

    static constexpr int kMaxAttempts = 4;
    Gateway& gateway_;
    Clock& clock_;
    long long lastId_ = 0;
    std::mt19937 random_{std::random_device{}()};
};

// Everything below only drives the sender with a pretend gateway and clock.
class PretendClock : public Clock {
public:
    long long now() const override { return time_; }

    void sleep(long long ms) override { time_ += ms; }

private:
    long long time_ = 0;
};

/** The last answer repeats. */
class PretendGateway : public Gateway {
public:
    PretendGateway(std::vector<std::string> answers, Clock& clock) : answers_(std::move(answers)), clock_(clock) {}

    void send(long long id, const Order& order) override {
        const std::string& answer = answers_[std::min(messages, answers_.size() - 1)];
        messages++;
        if (clock_.now() >= order.goodUntil) late++;
        if (answer == "busy") throw Busy();
        if (answer == "lost on the way") {
            clock_.sleep(50);
            throw NoReply();
        }
        if (!live.contains(id) && answer == "refused") throw Refused();
        live.insert(id);
        if (answer == "live but reply lost") {
            clock_.sleep(50);
            throw NoReply();
        }
    }

    std::set<long long> live;
    std::size_t messages = 0;
    int late = 0;

private:
    std::vector<std::string> answers_;
    Clock& clock_;
};

class SubmitScript {
public:
    SubmitScript(const std::vector<std::string>& answers, long long goodUntil) : gateway_(answers, clock_), goodUntil_(goodUntil) {}

    std::string submit() {
        switch (sender_.submit(Order{goodUntil_})) {
            case Status::ACCEPTED: return "ACCEPTED";
            case Status::REJECTED: return "REJECTED";
            case Status::UNKNOWN: return "UNKNOWN";
        }
        return "";
    }

    std::size_t liveOrders() const { return gateway_.live.size(); }

    std::size_t messagesSent() const { return gateway_.messages; }

    int sentTooLate() const { return gateway_.late; }

private:
    PretendClock clock_;
    PretendGateway gateway_;
    OrderSender sender_{gateway_, clock_};
    long long goodUntil_;
};
