#include <optional>
#include <queue>
#include <string>
#include <unordered_map>
#include <vector>

/** Keeps the quantity of every symbol from numbered updates, and repairs gaps. */
class FeedHandler {
public:
    void onUpdate(long long number, const std::string& symbol, long long change) {
        if (number <= applied_) return;
        const Update update{number, symbol, change};
        if (!recovering_) {
            if (number == applied_ + 1) {
                apply(update);
                return;
            }
            recovering_ = true;
            gaps_++;
        }
        early_.push(update);
        catchUp();
    }

    void onSnapshot(long long number, const std::unordered_map<std::string, long long>& snapshot) {
        if (number <= applied_) return;
        quantities_ = snapshot;
        applied_ = number;
        catchUp();
    }

    bool isLive() const { return !recovering_; }

    std::optional<long long> quantity(const std::string& symbol) const {
        if (recovering_) return std::nullopt;
        const auto found = quantities_.find(symbol);
        return found == quantities_.end() ? 0 : found->second;
    }

    long long lastApplied() const { return applied_; }

    long long gaps() const { return gaps_; }

private:
    struct Update {
        long long number;
        std::string symbol;
        long long change;
    };

    struct ComesLater {
        bool operator()(const Update& a, const Update& b) const { return a.number > b.number; }
    };

    void apply(const Update& update) {
        quantities_[update.symbol] += update.change;
        applied_ = update.number;
    }

    void catchUp() {
        while (!early_.empty() && early_.top().number <= applied_ + 1) {
            // A repeat, or an update the snapshot already covers, is only thrown away.
            if (early_.top().number == applied_ + 1) apply(early_.top());
            early_.pop();
        }
        if (early_.empty()) recovering_ = false;
    }

    std::unordered_map<std::string, long long> quantities_;
    long long applied_ = 0;  // number of the last update included in quantities_
    bool recovering_ = false;
    long long gaps_ = 0;
    /** Updates that cannot be applied yet, lowest number on top. */
    std::priority_queue<Update, std::vector<Update>, ComesLater> early_;
};
