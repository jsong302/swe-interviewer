#include <algorithm>
#include <cstddef>
#include <exception>
#include <functional>
#include <iterator>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

struct PictureError : std::exception {};

struct Message {
    std::string id;
    long long day;
    std::string picture;  // the name of its file, empty when there is none
};

inline void logInfo(const std::string&) {}

inline void logWarning(const std::string&) {}

class MessageStore {
public:
    void add(const Message& message) { rows_.push_back(message); }

    std::vector<Message> olderThan(long long day, int skip, int limit) const {
        std::vector<Message> old;
        std::ranges::copy_if(rows_, std::back_inserter(old), [day](const Message& m) { return m.day < day; });
        std::ranges::stable_sort(old, {}, &Message::day);
        old.erase(old.begin(), old.begin() + std::min<std::ptrdiff_t>(skip, std::ssize(old)));
        if (std::ssize(old) > limit) old.resize(limit);
        return old;
    }

    void remove(const std::vector<std::string>& ids) {
        std::erase_if(rows_, [&](const Message& m) { return std::ranges::find(ids, m.id) != ids.end(); });
    }

    const std::vector<Message>& rows() const { return rows_; }

private:
    std::vector<Message> rows_;
};

class PictureStore {
public:
    void add(const std::string& name) { names_.push_back(name); }

    void fail(const std::string& name, int times) { faults_[name] = times; }

    void remove(const std::string& name) {
        if (int& left = faults_[name]; left > 0) {
            left--;
            throw PictureError();
        }
        std::erase(names_, name);
    }

    const std::vector<std::string>& names() const { return names_; }

private:
    std::vector<std::string> names_;
    std::unordered_map<std::string, int> faults_;  // name -> how many more times it fails
};

class Cleanup {
public:
    Cleanup(MessageStore& messages, PictureStore& pictures, std::function<void()> pause, int batch = 500)
        : messages_(messages), pictures_(pictures), pause_(std::move(pause)), batch_(batch) {}

    /** Deletes the messages that are more than kKeepDays days old. Keeps those whose picture cannot be deleted. */
    void run(long long today) {
        const long long firstKept = today - kKeepDays;
        int deleted = 0;
        int kept = 0;
        while (true) {
            const std::vector<Message> old = messages_.olderThan(firstKept, kept, batch_);
            if (old.empty()) break;
            std::vector<std::string> gone;
            for (const Message& m : old) {
                if (removePicture(m)) {
                    gone.push_back(m.id);
                } else {
                    kept++;
                }
            }
            messages_.remove(gone);
            deleted += static_cast<int>(gone.size());
            pause_();  // lets the site write its new messages
        }
        logInfo("deleted " + std::to_string(deleted) + " messages, " + std::to_string(kept) + " are left for the next run");
    }

private:
    /** Whether the message has no picture any more. */
    bool removePicture(const Message& message) {
        if (message.picture.empty()) return true;
        try {
            pictures_.remove(message.picture);
            return true;
        } catch (const PictureError&) {
            logWarning("message " + message.id + ": picture not deleted");
            return false;
        }
    }

    static constexpr int kKeepDays = 90;

    MessageStore& messages_;
    PictureStore& pictures_;
    std::function<void()> pause_;
    int batch_;
};

class Harness {
public:
    explicit Harness(int batch) : cleanup_(store_, files_, [] {}, batch) {}

    void message(const std::string& id, long long day, const std::string& picture) {
        store_.add({id, day, picture});
        if (!picture.empty()) files_.add(picture);
    }

    void failPicture(const std::string& name, int times) { files_.fail(name, times); }

    void run(long long today) {
        cleanup_.run(today);
    }

    std::vector<std::string> messages() const {
        std::vector<std::string> ids;
        for (const Message& m : store_.rows()) ids.push_back(m.id);
        return ids;
    }

    std::vector<std::string> pictures() const { return files_.names(); }

private:
    MessageStore store_;
    PictureStore files_;
    Cleanup cleanup_;
};
