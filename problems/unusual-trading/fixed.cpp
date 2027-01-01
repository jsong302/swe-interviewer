#include <exception>
#include <map>
#include <memory>
#include <mutex>
#include <string>
#include <tuple>
#include <utility>
#include <vector>

struct StoreDown : std::exception {};

using Row = std::tuple<std::string, long long, int, long long>;  // symbol, day, minute, volume

using Totals = std::map<std::pair<std::string, int>, long long>;  // symbol, minute -> volume of several days

/** A database table with one row for each symbol, day and minute with trades. */
class VolumeStore {
public:
    void save(const std::string& symbol, long long day, int minute, long long volume) {
        check();
        rows_[{symbol, minute, day}] = volume;
    }

    /** One query: the volume of each symbol and minute, added up over these days. */
    Totals totals(long long firstDay, long long lastDay) const {
        check();
        Totals totals;
        for (const auto& [key, volume] : rows_) {
            const auto& [symbol, minute, day] = key;
            if (firstDay <= day && day <= lastDay) totals[{symbol, minute}] += volume;
        }
        return totals;
    }

    void setDown(bool down) { down_ = down; }

private:
    void check() const {
        if (down_) throw StoreDown();
    }

    bool down_ = false;
    std::map<std::tuple<std::string, int, long long>, long long> rows_;  // symbol, minute, day -> volume
};

/** In the service another thread empties it into the store, and keeps a row until it is saved. */
class SaveQueue {
public:
    void put(Row row) {
        const std::lock_guard lock(mutex_);
        rows_.push_back(std::move(row));
    }

private:
    std::mutex mutex_;
    std::vector<Row> rows_;
};

/** Tells whether a symbol traded unusually much in the minute that just ended. */
class VolumeAlert {
public:
    VolumeAlert(VolumeStore& store, SaveQueue& queue, long long limit, long long factor)
        : store_(store), queue_(queue), limit_(limit), factor_(factor) {}

    /**
     * Whether the totals for this day are loaded. The thread that saves the rows calls this before trading starts,
     * after the last rows of the day before, and then every 30 seconds until it returns true.
     */
    bool load(long long day) {
        try {
            replaceTotals(std::make_shared<const Totals>(store_.totals(day - kDays, day - 1)));
            return true;
        } catch (const StoreDown&) {
            replaceTotals(std::make_shared<const Totals>());  // the fixed limit decides until a load works
            return false;
        }
    }

    bool onMinute(const std::string& symbol, long long day, int minute, long long volume) {
        queue_.put({symbol, day, minute, volume});
        const std::shared_ptr<const Totals> totals = currentTotals();
        const auto found = totals->find({symbol, minute});
        if (found == totals->end()) return volume > limit_;
        // volume > factor * average, without rounding. A day without trades counts as 0.
        return volume * kDays > factor_ * found->second;
    }

private:
    void replaceTotals(std::shared_ptr<const Totals> totals) {
        const std::lock_guard lock(mutex_);
        totals_ = std::move(totals);
    }

    std::shared_ptr<const Totals> currentTotals() {
        const std::lock_guard lock(mutex_);
        return totals_;
    }

    static constexpr int kDays = 20;

    VolumeStore& store_;
    SaveQueue& queue_;
    long long limit_;
    long long factor_;
    std::mutex mutex_;
    std::shared_ptr<const Totals> totals_ = std::make_shared<const Totals>();
};

class Harness {
public:
    Harness(long long limit, long long factor, const std::vector<Row>& rows, long long today, bool down)
        : alert_(store_, queue_, limit, factor), today_(today) {
        for (const auto& [symbol, day, minute, volume] : rows) store_.save(symbol, day, minute, volume);
        storeDown(down);
    }

    void storeDown(bool down) {
        store_.setDown(down);
        loaded_ = loaded_ || alert_.load(today_);
    }

    /** Whether an alert went out. */
    bool minute(const std::string& symbol, int minute, long long volume) {
        return alert_.onMinute(symbol, today_, minute, volume);
    }

private:
    VolumeStore store_;
    SaveQueue queue_;
    VolumeAlert alert_;
    long long today_;
    bool loaded_ = false;
};
