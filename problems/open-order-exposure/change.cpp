#include <cstddef>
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

class FillWriter {
public:
    FillWriter(Db& db, std::size_t maxRows, long long maxWait) : db_(db), maxRows_(maxRows), maxWait_(maxWait) {}

    void onFill(long long fill, long long now) {
        const std::lock_guard lock(mutex_);
        pending_.push_back(fill);
        lastFill_ = now;
        if (pending_.size() == maxRows_) flush();
    }

    void onTimer(long long now) {
        const std::lock_guard lock(mutex_);
        if (!pending_.empty() && now - lastFill_ >= maxWait_) flush();
    }

    void close() { db_.close(); }

private:
    void flush() {
        std::vector<long long> rows;
        rows.swap(pending_);
        try {
            db_.insert(rows);
        } catch (const DbError& e) {
            logWarning("insert of " + std::to_string(rows.size()) + " fills failed: " + e.what());
        }
    }

    Db& db_;
    const std::size_t maxRows_;
    const long long maxWait_;
    std::mutex mutex_;
    std::vector<long long> pending_;
    long long lastFill_ = 0;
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
