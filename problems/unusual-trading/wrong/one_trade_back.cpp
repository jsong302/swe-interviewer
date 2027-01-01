// stage: 1
#include <deque>
#include <iterator>
#include <list>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

/** Volume, highest and lowest price of the trades in the last `length` ms, and the alerts that follow from them. */
class TradeWindow {
public:
    TradeWindow(long long length, long long maxVolume, long long maxRange)
        : length_(length), maxVolume_(maxVolume), maxRange_(maxRange) {}

    void onTrade(const std::string& id, long long time, long long price, long long qty) {
        dropOld(time);
        trades_.push_back({id, time, price, qty});
        byId_[id] = std::prev(trades_.end());
        total_ += qty;
        rank(trades_.back());
    }

    bool cancel(const std::string& id, long long now) {
        dropOld(now);
        const auto found = byId_.find(id);
        if (found == byId_.end()) return false;
        const auto trade = found->second;
        total_ -= trade->qty;
        if (trade != trades_.begin()) {
            const Trade* before = &*std::prev(trade);
            if (highs_.front() == &*trade) highs_.push_front(before);
            if (lows_.front() == &*trade) lows_.push_front(before);
        }
        std::erase(highs_, &*trade);
        std::erase(lows_, &*trade);
        byId_.erase(found);
        trades_.erase(trade);
        return true;
    }

    long long volume(long long now) {
        dropOld(now);
        return total_;
    }

    std::optional<long long> high(long long now) {
        dropOld(now);
        if (highs_.empty()) return std::nullopt;
        return highs_.front()->price;
    }

    std::optional<long long> low(long long now) {
        dropOld(now);
        if (lows_.empty()) return std::nullopt;
        return lows_.front()->price;
    }

    std::vector<std::string> alerts(long long now) {
        dropOld(now);
        std::vector<std::string> found;
        if (total_ > maxVolume_) found.push_back("volume");
        if (!highs_.empty() && !lows_.empty() && highs_.front()->price - lows_.front()->price > maxRange_) {
            found.push_back("range");
        }
        return found;
    }

private:
    struct Trade {
        std::string id;
        long long time;
        long long price;
        long long qty;
    };

    void rank(const Trade& trade) {
        while (!highs_.empty() && highs_.back()->price <= trade.price) highs_.pop_back();
        highs_.push_back(&trade);
        while (!lows_.empty() && lows_.back()->price >= trade.price) lows_.pop_back();
        lows_.push_back(&trade);
    }

    void dropOld(long long now) {
        while (!trades_.empty() && now - trades_.front().time >= length_) {
            const Trade& oldest = trades_.front();
            total_ -= oldest.qty;
            if (!highs_.empty() && highs_.front() == &oldest) highs_.pop_front();
            if (!lows_.empty() && lows_.front() == &oldest) lows_.pop_front();
            byId_.erase(oldest.id);
            trades_.pop_front();
        }
    }

    const long long length_;
    const long long maxVolume_;
    const long long maxRange_;
    std::list<Trade> trades_;  // oldest first
    std::unordered_map<std::string, std::list<Trade>::iterator> byId_;
    std::deque<const Trade*> highs_;  // the highest trade, then the highest of those after it, and so on
    std::deque<const Trade*> lows_;   // the same for the lowest
    long long total_ = 0;
};
