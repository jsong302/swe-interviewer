#include <algorithm>
#include <cstdlib>
#include <map>
#include <set>
#include <utility>

class Position {
public:
    long long fill(long long qty, long long price) {
        const int fillSide = qty > 0 ? 1 : -1;
        long long left = std::abs(qty);
        long long profit = 0;
        while (left > 0 && !lots_.empty() && fillSide != side_) profit += closeFrom(lots_.begin(), left, price);
        if (left > 0) open(fillSide, left, price);
        return profit;
    }

    long long closeWorst(long long qty, long long price) {
        long long profit = 0;
        while (qty > 0 && !lots_.empty()) {
            const long long age = worstFirst_.begin()->second;
            profit += closeFrom(lots_.find(age), qty, price);
        }
        return profit;
    }

    long long openProfit(long long mark) const { return side_ * (shares_ * mark - cost_); }

private:
    struct Lot {
        long long price;
        long long shares;
    };
    using Lots = std::map<long long, Lot>;  // by age, so the oldest comes first

    void open(int side, long long qty, long long price) {
        side_ = side;
        const long long age = ++opened_;
        lots_.emplace_hint(lots_.end(), age, Lot{price, qty});
        worstFirst_.emplace(-side_ * price, age);
        shares_ += qty;
        cost_ += qty * price;
    }

    /** Closes up to `left` shares of one lot, takes them off `left`, and returns what they earned. */
    long long closeFrom(Lots::iterator at, long long& left, long long price) {
        auto& [age, lot] = *at;
        const long long closed = std::min(left, lot.shares);
        const long long profit = side_ * closed * (price - lot.price);
        left -= closed;
        lot.shares -= closed;
        shares_ -= closed;
        cost_ -= closed * lot.price;
        if (lot.shares == 0) {
            worstFirst_.erase({-side_ * lot.price, age});
            lots_.erase(at);
        }
        return profit;
    }

    int side_ = 1;  // 1 when long, -1 when short; only meaningful while a lot is open
    Lots lots_;
    std::set<std::pair<long long, long long>> worstFirst_;  // (-side * price, age) of every open lot
    long long shares_ = 0;
    long long cost_ = 0;  // sum of shares * price over the open lots
    long long opened_ = 0;
};
