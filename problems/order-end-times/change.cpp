#include <atomic>
#include <chrono>
#include <cstddef>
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
        if (closed_ || waiting_ >= capacity_) return false;
        waiting_++;
        pending_.push_back(fill);
        return true;
    }

    void run() {
        while (!closed_) {
            drain();
            std::this_thread::sleep_for(std::chrono::milliseconds(10));
        }
    }

    void drain() {
        std::vector<std::string> batch;
        batch.swap(pending_);
        try {
            for (const std::string& fill : batch) {
                file_.write(fill);
                file_.flush();
            }
        } catch (const FileError& e) {
            logError(std::string("journal write failed: ") + e.what());
        }
        waiting_ -= batch.size();
    }

    void close() { closed_ = true; }

private:
    JournalFile& file_;
    const std::size_t capacity_;
    std::vector<std::string> pending_;
    std::size_t waiting_ = 0;
    std::atomic<bool> closed_{false};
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
