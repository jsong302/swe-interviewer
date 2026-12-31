#include <chrono>
#include <cstddef>
#include <iterator>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

struct FileError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

class JournalFile {
public:
    virtual ~JournalFile() = default;
    virtual void write(const std::string& fill) = 0;
    virtual void flush() = 0;  // throws FileError
};

inline void logError(const std::string&) {}

class FillJournal {
public:
    FillJournal(JournalFile& file, std::size_t capacity) : file_(file), capacity_(capacity) {}

    bool add(const std::string& fill) {
        const std::lock_guard lock(mutex_);
        if (closed_ || pending_.size() >= capacity_) return false;
        pending_.push_back(fill);
        return true;
    }

    void run() {
        while (!isClosed()) {
            drain();
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
        }
    }

    /** Saves what is waiting. Fills leave the list only once they are saved. */
    bool drain() {
        const std::lock_guard writing(writer_);
        const std::vector<std::string> batch = waiting();
        if (batch.empty()) return true;
        try {
            for (const std::string& fill : batch) file_.write(fill);
            file_.flush();
        } catch (const FileError& e) {
            logError(std::to_string(batch.size()) + " fills still waiting: " + e.what());
            return false;
        }
        const std::lock_guard lock(mutex_);
        pending_.erase(pending_.begin(), pending_.begin() + std::ssize(batch));
        return true;
    }

    void close() {
        {
            const std::lock_guard lock(mutex_);
            closed_ = true;
        }
        if (!drain()) throw FileError("closed with unsaved fills");
    }

private:
    bool isClosed() {
        const std::lock_guard lock(mutex_);
        return closed_;
    }

    std::vector<std::string> waiting() {
        const std::lock_guard lock(mutex_);
        return pending_;
    }

    JournalFile& file_;
    const std::size_t capacity_;
    std::mutex writer_;  // one writer at a time: run() or close()
    std::mutex mutex_;   // guards everything below, never held while the disk works
    std::vector<std::string> pending_;  // accepted and not yet saved
    bool closed_ = false;
};

// Everything below only drives the journal with a pretend file, from one thread.
class PretendFile : public JournalFile {
public:
    void write(const std::string& fill) override { unsaved_.push_back(fill); }

    void flush() override {
        flushes++;
        std::vector<std::string> lines;
        lines.swap(unsaved_);
        if (failures > 0) {
            failures--;
            throw FileError("disk full");
        }
        saved.insert(saved.end(), lines.begin(), lines.end());
    }

    std::vector<std::string> saved;
    int flushes = 0;
    int failures = 0;

private:
    std::vector<std::string> unsaved_;
};

class JournalScript {
public:
    explicit JournalScript(std::size_t capacity) : journal_(file_, capacity) {}

    bool add(const std::string& fill) { return journal_.add(fill); }

    void drain() { journal_.drain(); }

    void close() { journal_.close(); }

    void failFlushes(int count) { file_.failures = count; }

    std::vector<std::string> saved() const { return file_.saved; }

    int flushes() const { return file_.flushes; }

private:
    PretendFile file_;
    FillJournal journal_;
};
