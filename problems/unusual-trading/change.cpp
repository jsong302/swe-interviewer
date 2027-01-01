#include <exception>
#include <iterator>
#include <map>
#include <numeric>
#include <string>
#include <tuple>
#include <vector>

struct StoreDown : std::exception {};

using Row = std::tuple<std::string, long long, int, long long>;  // symbol, day, minute, volume

/** A database table with one row for each symbol, day and minute with trades. */
class VolumeStore {
public:
    void save(const std::string& symbol, long long day, int minute, long long volume) {
        check();
        rows_[{symbol, minute, day}] = volume;
    }

    std::vector<long long> volumes(const std::string& symbol, int minute, long long firstDay, long long lastDay) const {
        check();
        std::vector<long long> found;
        const auto end = rows_.upper_bound({symbol, minute, lastDay});
        for (auto row = rows_.lower_bound({symbol, minute, firstDay}); row != end; ++row) found.push_back(row->second);
        return found;
    }

    void setDown(bool down) { down_ = down; }

private:
    void check() const {
        if (down_) throw StoreDown();
    }

    bool down_ = false;
    std::map<std::tuple<std::string, int, long long>, long long> rows_;  // symbol, minute, day -> volume
};

/** Tells whether a symbol traded unusually much in the minute that just ended. */
class VolumeAlert {
public:
    VolumeAlert(VolumeStore& store, long long limit, long long factor) : store_(store), limit_(limit), factor_(factor) {}

    bool onMinute(const std::string& symbol, long long day, int minute, long long volume) {
        store_.save(symbol, day, minute, volume);
        const std::vector<long long> past = store_.volumes(symbol, minute, day - kDays, day);
        if (past.empty()) return volume > limit_;
        const long long total = std::accumulate(past.begin(), past.end(), 0LL);
        // volume > factor * average, without rounding
        return volume * std::ssize(past) > factor_ * total;
    }

private:
    static constexpr int kDays = 20;

    VolumeStore& store_;
    long long limit_;
    long long factor_;
};

class Harness {
public:
    Harness(long long limit, long long factor, const std::vector<Row>& rows, long long today, bool down)
        : alert_(store_, limit, factor), today_(today) {
        for (const auto& [symbol, day, minute, volume] : rows) store_.save(symbol, day, minute, volume);
        store_.setDown(down);
    }

    void storeDown(bool down) { store_.setDown(down); }

    /** Whether an alert went out. */
    bool minute(const std::string& symbol, int minute, long long volume) {
        try {
            return alert_.onMinute(symbol, today_, minute, volume);
        } catch (const StoreDown&) {
            return false;
        }
    }

private:
    VolumeStore store_;
    VolumeAlert alert_;
    long long today_;
};
