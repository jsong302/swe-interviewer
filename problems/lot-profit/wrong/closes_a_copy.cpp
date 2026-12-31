// stage: 1
#include <algorithm>
#include <cstdlib>
#include <deque>

class Position {
public:
    long long fill(long long qty, long long price) {
        const int fillSide = qty > 0 ? 1 : -1;
        long long left = std::abs(qty), profit = 0;
        while (left > 0 && !lots_.empty() && fillSide != side_) {
            auto lot = lots_.front();
            const long long closed = std::min(left, lot.shares);
            profit += side_ * closed * (price - lot.price);
            left -= closed;
            lot.shares -= closed;
            if (lot.shares == 0) lots_.pop_front();
        }
        if (left > 0) {
            side_ = fillSide;
            lots_.push_back({price, left});
        }
        return profit;
    }

    long long openProfit(long long mark) const {
        long long total = 0;
        for (const Lot& lot : lots_) total += side_ * lot.shares * (mark - lot.price);
        return total;
    }

private:
    struct Lot {
        long long price, shares;
    };

    std::deque<Lot> lots_;
    int side_ = 1;
};
