#include <cstdlib>
#include <mutex>
#include <string>
#include <unordered_map>

struct Limits {
    long long maxPosition;
    long long maxPercent;
};

class LimitsFile {
public:
    explicit LimitsFile(Limits limits) : limits_(limits) {}

    Limits read() const { return limits_; }

private:
    Limits limits_;
};

class RiskCheck {
public:
    explicit RiskCheck(const LimitsFile& limitsFile) : limitsFile_(limitsFile), limits_(limitsFile.read()) {}

    /** Runs every 30 seconds, away from the thread that sends orders. */
    void onTimer() {
        const Limits fresh = limitsFile_.read();  // if this throws, the last good limits stay
        const std::lock_guard lock(mutex_);
        limits_ = fresh;
    }

    void onTradePrice(const std::string& symbol, long long price) { last_[symbol] = price; }

    bool allow(const std::string& symbol, long long shares, long long price) {
        const Limits limits = currentLimits();
        const auto last = last_.find(symbol);
        if (last == last_.end()) return false;
        if (std::abs(price - last->second) * 100 > last->second * limits.maxPercent) return false;
        BySymbol& open = side(shares);
        const long long openAfter = valueOr(open, symbol, 0) + shares;
        // The worst case: every open order on this side fills, and none on the other.
        if (std::abs(valueOr(position_, symbol, 0) + openAfter) > limits.maxPosition) return false;
        open[symbol] = openAfter;
        return true;
    }

    void onFill(const std::string& symbol, long long shares) {
        position_[symbol] += shares;
        side(shares)[symbol] -= shares;
    }

    void onCancel(const std::string& symbol, long long shares) { side(shares)[symbol] -= shares; }

private:
    using BySymbol = std::unordered_map<std::string, long long>;

    static long long valueOr(const BySymbol& values, const std::string& symbol, long long fallback) {
        const auto found = values.find(symbol);
        return found == values.end() ? fallback : found->second;
    }

    BySymbol& side(long long shares) { return shares > 0 ? openBuys_ : openSells_; }

    /** The lock is held only to copy two numbers, never during a read of the file. */
    Limits currentLimits() {
        const std::lock_guard lock(mutex_);
        return limits_;
    }

    const LimitsFile& limitsFile_;
    std::mutex mutex_;  // guards limits_
    Limits limits_;
    BySymbol position_;   // shares held, negative when short
    BySymbol openBuys_;   // shares in open buy orders
    BySymbol openSells_;  // the same for sells, as a negative number
    BySymbol last_;       // last trade price
};

class Harness {
public:
    Harness(long long maxPosition, long long maxPercent) : file_(Limits{maxPosition, maxPercent}) {}

    void tradePrice(const std::string& symbol, long long price) { check_.onTradePrice(symbol, price); }

    bool allow(const std::string& symbol, long long shares, long long price) { return check_.allow(symbol, shares, price); }

    void fill(const std::string& symbol, long long shares) { check_.onFill(symbol, shares); }

    void cancel(const std::string& symbol, long long shares) { check_.onCancel(symbol, shares); }

private:
    LimitsFile file_;
    RiskCheck check_{file_};
};
