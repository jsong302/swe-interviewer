// stage: 1
#include <algorithm>
#include <optional>
#include <string>
#include <unordered_map>
#include <vector>

/** Open orders, kept in arrays made once at the start of the day. */
class OrderTable {
public:
    explicit OrderTable(int capacity) : symbols_(capacity), ids_(capacity), qty_(capacity), price_(capacity) {
        for (int row = capacity - 1; row >= 0; row--) free_.push_back(row);
    }

    bool add(const std::string& id, const std::string& symbol, long long shares, long long cents) {
        if (rowOf_.contains(id) || free_.empty()) return false;
        const int row = free_.back();
        free_.pop_back();
        symbols_[row] = symbol;
        ids_[row] = id;
        qty_[row] = shares;
        price_[row] = cents;
        rowOf_[id] = row;
        rowsOf_[symbol].push_back(row);
        return true;
    }

    long long fill(const std::string& id, long long shares) {
        const auto found = rowOf_.find(id);
        if (found == rowOf_.end()) return -1;
        const int row = found->second;
        const long long left = std::max(0LL, qty_[row] - shares);
        qty_[row] = left;
        if (left == 0) close(id);
        return left;
    }

    bool cancel(const std::string& id) {
        if (!rowOf_.contains(id)) return false;
        close(id);
        return true;
    }

    std::optional<std::string> symbolOf(const std::string& id) const {
        const auto found = rowOf_.find(id);
        if (found == rowOf_.end()) return std::nullopt;
        return symbols_[found->second];
    }

    long long exposure(const std::string& symbol) {
        long long total = 0;
        for (const int row : openRows(symbol)) total += qty_[row] * price_[row];
        return total;
    }

    std::vector<std::string> orders(const std::string& symbol) {
        std::vector<std::string> out;
        for (const int row : openRows(symbol)) out.push_back(ids_[row]);
        return out;
    }

private:
    void close(const std::string& id) {
        const int row = rowOf_.at(id);
        rowOf_.erase(id);
        qty_[row] = 0;
        free_.push_back(row);
    }

    /** Drops the rows of finished orders, then returns what is left. */
    const std::vector<int>& openRows(const std::string& symbol) {
        std::vector<int>& rows = rowsOf_[symbol];
        std::erase_if(rows, [&](int row) { return qty_[row] == 0 || symbols_[row] != symbol; });
        return rows;
    }

    std::vector<std::string> symbols_;
    std::vector<std::string> ids_;
    std::vector<long long> qty_;  // shares still open, 0 when the row is not in use
    std::vector<long long> price_;
    std::vector<int> free_;
    std::unordered_map<std::string, int> rowOf_;                // order id -> row
    std::unordered_map<std::string, std::vector<int>> rowsOf_;  // symbol -> rows, oldest order first
};
