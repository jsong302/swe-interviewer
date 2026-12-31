#include <cstdlib>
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
    explicit RiskCheck(const LimitsFile& limitsFile) : limitsFile_(limitsFile) {}

    void onTradePrice(const std::string& symbol, long long price) { last_[symbol] = price; }

    bool allow(const std::string& symbol, long long shares, long long price) {
        const Limits limits = limitsFile_.read();
        const long long openAfter = valueOr(open_, symbol, 0) + shares;
        const long long after = valueOr(position_, symbol, 0) + openAfter;
        if (std::abs(after) > limits.maxPosition) return false;
        open_[symbol] = openAfter;
        const long long last = valueOr(last_, symbol, price);
        if (std::abs(price - last) * 100 > last * limits.maxPercent) return false;
        return true;
    }

    void onFill(const std::string& symbol, long long shares) {
        position_[symbol] += shares;
        open_[symbol] -= shares;
    }

    void onCancel(const std::string& symbol, long long shares) { open_[symbol] -= shares; }

private:
    using BySymbol = std::unordered_map<std::string, long long>;

    static long long valueOr(const BySymbol& values, const std::string& symbol, long long fallback) {
        const auto found = values.find(symbol);
        return found == values.end() ? fallback : found->second;
    }

    const LimitsFile& limitsFile_;
    BySymbol position_;  // shares held, negative when short
    BySymbol open_;      // shares in open orders, sells negative
    BySymbol last_;      // last trade price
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
