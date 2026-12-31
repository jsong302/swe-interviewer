// stage: 2
#include <algorithm>
#include <vector>

class PriceHistory {
public:
    void onTrade(long long, int second, long long price) { trades_.push_back({second, price}); }

    long long worstFall(int start, int end) const {
        long long high = 0, worst = 0;
        for (const Trade& trade : trades_) {
            if (trade.second < start) continue;
            if (trade.second > end) break;
            high = std::max(high, trade.price);
            worst = std::max(worst, high - trade.price);
        }
        return worst;
    }

private:
    struct Trade {
        int second;
        long long price;
    };

    std::vector<Trade> trades_;
};
