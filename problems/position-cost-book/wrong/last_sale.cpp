// stage: 1
#include <optional>
#include <string>
#include <unordered_map>

/** Share positions at average cost. Money is in whole cents. */
class PositionBook {
public:
    /** The commission is in hundredths of a cent per share. */
    explicit PositionBook(long long commission) : commission_(commission) {}

    void buy(const std::string& symbol, long long qty, long long price) {
        Position& pos = positions_[symbol];
        pos.qty += qty;
        pos.cost += qty * price + commissionFor(qty);
    }

    long long sell(const std::string& symbol, long long qty, long long price) {
        Position& pos = positions_.at(symbol);
        const long long released = qty == pos.qty ? pos.cost : qty * unitCost(pos);
        const long long made = qty * price - commissionFor(qty) - released;
        pos.qty -= qty;
        pos.cost -= released;
        profit_ += made;
        return made;
    }

    void split(const std::string& symbol, long long ratio) {
        const auto found = positions_.find(symbol);
        if (found != positions_.end()) found->second.qty *= ratio;
    }

    std::optional<long long> averageCost(const std::string& symbol) const {
        const auto found = positions_.find(symbol);
        if (found == positions_.end() || found->second.qty == 0) return std::nullopt;
        return unitCost(found->second);
    }

    long long openCost(const std::string& symbol) const {
        const auto found = positions_.find(symbol);
        return found == positions_.end() ? 0 : found->second.cost;
    }

    long long realised() const { return profit_; }

private:
    struct Position {
        long long qty = 0;
        long long cost = 0;
    };

    static long long unitCost(const Position& pos) { return divide(pos.cost, pos.qty); }

    long long commissionFor(long long qty) const { return divide(qty * commission_, 100); }

    /** Division rounded half up, for amounts that are not negative. */
    static long long divide(long long amount, long long by) { return (2 * amount + by) / (2 * by); }

    long long commission_;
    std::unordered_map<std::string, Position> positions_;
    long long profit_ = 0;
};
