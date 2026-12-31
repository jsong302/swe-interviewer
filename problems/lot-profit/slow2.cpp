// stage: 3
#include <algorithm>
#include <cstdlib>
#include <list>

class Position {
public:
    long long fill(long long qty, long long price) {
        const int fillSide = qty > 0 ? 1 : -1;
        long long left = std::abs(qty), profit = 0;
        while (left > 0 && !lots_.empty() && fillSide != side_) profit += closeFrom(lots_.begin(), left, price);
        if (left > 0) {
            side_ = fillSide;
            lots_.push_back({price, left});
            shares_ += left;
            cost_ += left * price;
        }
        return profit;
    }

    long long closeWorst(long long qty, long long price) {
        long long profit = 0;
        while (qty > 0 && !lots_.empty()) {
            const auto worst = std::max_element(lots_.begin(), lots_.end(), [&](const Lot& a, const Lot& b) {
                return side_ * a.price < side_ * b.price;
            });
            profit += closeFrom(worst, qty, price);
        }
        return profit;
    }

    long long openProfit(long long mark) const { return side_ * (shares_ * mark - cost_); }

private:
    struct Lot {
        long long price, shares;
    };

    long long closeFrom(std::list<Lot>::iterator lot, long long& left, long long price) {
        const long long closed = std::min(left, lot->shares);
        const long long profit = side_ * closed * (price - lot->price);
        left -= closed;
        lot->shares -= closed;
        shares_ -= closed;
        cost_ -= closed * lot->price;
        if (lot->shares == 0) lots_.erase(lot);
        return profit;
    }

    std::list<Lot> lots_;  // oldest first
    int side_ = 1;
    long long shares_ = 0, cost_ = 0;
};
