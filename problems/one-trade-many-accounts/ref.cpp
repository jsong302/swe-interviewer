#include <algorithm>
#include <cstddef>
#include <numeric>
#include <string>
#include <unordered_map>
#include <vector>

/** Splits large trades among the accounts they were made for, piece by piece. */
class TradeSplitter {
public:
    void start(const std::string& tradeId, const std::vector<std::string>& accounts, const std::vector<long long>& wanted) {
        const long long total = std::accumulate(wanted.begin(), wanted.end(), 0LL);
        const std::vector<long long> none(wanted.size());
        trades_[tradeId] = Trade{accounts, wanted, total, none, none, 0};
    }

    std::vector<long long> traded(const std::string& tradeId, long long qty) {
        Trade& trade = trades_.at(tradeId);
        trade.waiting += qty;
        std::vector<long long> parts;
        for (std::size_t i = 0; i < trade.wanted.size(); i++) {
            // In parts of a unit, total to a unit. What an account lost before stays its own.
            const long long exact = trade.lost[i] + qty * trade.wanted[i];
            parts.push_back(exact / trade.total);
            trade.lost[i] = exact % trade.total;
        }
        give(trade, parts);
        return parts;
    }

    std::vector<long long> finish(const std::string& tradeId) {
        Trade& trade = trades_.at(tradeId);
        const std::vector<long long>& lost = trade.lost;
        std::vector<std::size_t> order(lost.size());
        std::iota(order.begin(), order.end(), std::size_t{0});
        std::stable_sort(order.begin(), order.end(), [&](std::size_t a, std::size_t b) { return lost[a] > lost[b]; });
        std::vector<long long> parts(lost.size());
        for (long long k = 0; k < trade.waiting; k++) parts[order[k]] = 1;
        give(trade, parts);
        trades_.erase(tradeId);
        return parts;
    }

    std::vector<long long> given(const std::string& tradeId) const { return trades_.at(tradeId).given; }

    long long waiting(const std::string& tradeId) const { return trades_.at(tradeId).waiting; }

    long long holding(const std::string& account) const {
        const auto found = held_.find(account);
        return found == held_.end() ? 0 : found->second;
    }

private:
    struct Trade {
        std::vector<std::string> accounts;
        std::vector<long long> wanted;  // units each account asked for
        long long total = 0;
        std::vector<long long> given;
        std::vector<long long> lost;  // what rounding down took from each, in parts of a unit
        long long waiting = 0;  // traded, but not given to an account yet
    };

    void give(Trade& trade, const std::vector<long long>& parts) {
        for (std::size_t i = 0; i < parts.size(); i++) {
            trade.given[i] += parts[i];
            trade.waiting -= parts[i];
            held_[trade.accounts[i]] += parts[i];
        }
    }

    std::unordered_map<std::string, Trade> trades_;
    std::unordered_map<std::string, long long> held_;  // account -> units from all trades
};
