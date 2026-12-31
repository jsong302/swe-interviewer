#include <algorithm>
#include <cstddef>
#include <deque>
#include <iterator>
#include <mutex>
#include <stdexcept>
#include <string>
#include <vector>

struct DbError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

class Db {
public:
    virtual ~Db() = default;
    virtual void insert(const std::vector<long long>& rows) = 0;  // throws DbError
    virtual void close() = 0;
};

inline void logWarning(const std::string&) {}
inline void logError(const std::string&) {}

class FillWriter {
public:
    FillWriter(Db& db, std::size_t maxRows, long long maxWait) : db_(db), maxRows_(maxRows), maxWait_(maxWait) {}

    void onFill(long long fill, long long now) {
        const std::lock_guard lock(mutex_);
        pending_.push_back({now, fill});
    }

    void onTimer(long long now) {
        while (isDue(now) && writeBatch()) {
        }
    }

    void close() {
        while (!firstRows().empty() && writeBatch()) {
        }
        if (const auto left = firstRows(); !left.empty()) {
            logError("closing with fills not stored, the first is " + std::to_string(left.front()));
        }
        db_.close();
    }

private:
    struct Pending {
        long long time;
        long long fill;
    };

    bool isDue(long long now) {
        const std::lock_guard lock(mutex_);
        return pending_.size() >= maxRows_ || (!pending_.empty() && now - pending_.front().time >= maxWait_);
    }

    std::vector<long long> firstRows() {
        const std::lock_guard lock(mutex_);
        std::vector<long long> rows;
        for (std::size_t i = 0; i < std::min(maxRows_, pending_.size()); i++) rows.push_back(pending_[i].fill);
        return rows;
    }

    bool writeBatch() {
        const std::vector<long long> rows = firstRows();
        try {
            db_.insert(rows);
        } catch (const DbError& e) {
            logWarning("insert of " + std::to_string(rows.size()) + " fills failed, will retry: " + e.what());
            return false;
        }
        const std::lock_guard lock(mutex_);
        pending_.erase(pending_.begin(), pending_.begin() + std::ssize(rows));
        return true;
    }

    Db& db_;
    const std::size_t maxRows_;
    const long long maxWait_;
    std::mutex mutex_;  // held only to touch pending_, never during an insert
    std::deque<Pending> pending_;  // oldest first
};

// Everything below only drives the writer with a pretend database.
class PretendDb : public Db {
public:
    explicit PretendDb(std::size_t maxRows) : maxRows_(maxRows) {}

    void insert(const std::vector<long long>& more) override {
        if (failures > 0 || more.size() > maxRows_) {
            failures--;
            throw DbError("not available");
        }
        rows.insert(rows.end(), more.begin(), more.end());
    }

    void close() override {}

    std::vector<long long> rows;
    int failures = 0;

private:
    std::size_t maxRows_;
};

class Harness {
public:
    Harness(std::size_t maxRows, long long maxWait) : db_(maxRows), writer_(db_, maxRows, maxWait) {}

    void fill(long long id, long long now) { writer_.onFill(id, now); }

    void timer(long long now) { writer_.onTimer(now); }

    void failInserts(int count) { db_.failures = count; }

    void close() { writer_.close(); }

    std::vector<long long> stored() const { return db_.rows; }

private:
    PretendDb db_;
    FillWriter writer_;
};
