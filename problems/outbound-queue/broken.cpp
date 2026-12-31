#include <algorithm>
#include <list>
#include <map>
#include <optional>
#include <string>
#include <unordered_map>

/** One message waiting to go to the exchange. Numbers run 1, 2, 3, ... through the day. */
struct Message {
    std::string id;
    int kind;
    long long added;
    long long number;
};

class OutboundQueue {
public:
    explicit OutboundQueue(long long maxWait) : maxWait_(maxWait) {}

    bool add(const std::string& id, int kind, long long now) {
        now_ = now;
        if (byId_.contains(id)) return false;
        const Message message{id, kind, now, ++count_};
        const auto next = std::find_if(queue_.begin(), queue_.end(),
                                       [&](const Message& other) { return goesBefore(message, other); });
        const auto place = queue_.insert(next, message);
        byId_.emplace(id, place);
        byNumber_.emplace(message.number, place);
        return true;
    }

    bool withdraw(const std::string& id) {
        const auto found = byId_.find(id);
        if (found == byId_.end()) return false;
        take(found->second);
        return true;
    }

    std::optional<std::string> next(long long now) {
        now_ = now;
        if (queue_.empty()) return std::nullopt;
        return take(queue_.begin());
    }

    long long oldestWait(long long now) const {
        return byNumber_.empty() ? 0 : now - byNumber_.begin()->second->added;
    }

private:
    using Place = std::list<Message>::iterator;

    bool isLate(const Message& message) const { return now_ - message.added > maxWait_; }

    bool goesBefore(const Message& a, const Message& b) const {
        if (isLate(a) != isLate(b)) return isLate(a);
        if (!isLate(a) && a.kind != b.kind) return a.kind < b.kind;
        return a.number < b.number;
    }

    /** Takes a message out of the queue and returns its id. */
    std::string take(Place place) {
        const std::string id = place->id;
        byId_.erase(id);
        byNumber_.erase(place->number);
        queue_.erase(place);
        return id;
    }

    long long maxWait_;
    long long now_ = 0;
    long long count_ = 0;
    std::list<Message> queue_;  // the next message to go is at the front
    std::unordered_map<std::string, Place> byId_;
    std::map<long long, Place> byNumber_;
};
