#include <functional>
#include <mutex>
#include <optional>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <variant>

struct Instrument {
    long long lotSize;
};

struct ServiceDown : std::runtime_error {
    ServiceDown() : std::runtime_error("service down") {}
};

class ReferenceService {
public:
    virtual ~ReferenceService() = default;
    virtual std::optional<Instrument> load(const std::string& symbol) = 0;
};

using Clock = std::function<long long()>;

struct Entry {
    Instrument instrument;
    long long usedAt;
};

class InstrumentCache {
public:
    InstrumentCache(ReferenceService& service, Clock clock) : service_(service), clock_(std::move(clock)) {}

    std::optional<Instrument> get(const std::string& symbol) {
        const std::lock_guard lock(mutex_);
        const long long now = clock_();
        if (const auto found = entries_.find(symbol); found != entries_.end()) {
            Entry& entry = found->second;
            if (now - entry.usedAt < kMaxAgeMs) {
                entry.usedAt = now;
                return entry.instrument;
            }
            entries_.erase(found);
        }
        const std::optional<Instrument> instrument = service_.load(symbol);
        if (instrument) entries_.emplace(symbol, Entry{*instrument, now});
        return instrument;
    }

private:
    static constexpr long long kMaxAgeMs = 60'000;
    ReferenceService& service_;
    Clock clock_;
    std::mutex mutex_;
    std::unordered_map<std::string, Entry> entries_;
};

// Everything below only drives the cache with a pretend service and clock.
class PretendService : public ReferenceService {
public:
    std::optional<Instrument> load(const std::string& symbol) override {
        calls++;
        if (down) throw ServiceDown();
        const auto found = published.find(symbol);
        if (found == published.end()) return std::nullopt;
        return found->second;
    }

    std::unordered_map<std::string, Instrument> published;
    bool down = false;
    int calls = 0;
};

class CacheScript {
public:
    void publish(const std::string& symbol, long long lot) { service_.published.insert_or_assign(symbol, Instrument{lot}); }

    void setDown(bool down) { service_.down = down; }

    void setTime(long long now) { now_ = now; }

    std::variant<std::monostate, long long, std::string> get(const std::string& symbol) {
        try {
            const auto found = cache_.get(symbol);
            if (!found) return std::monostate{};
            return found->lotSize;
        } catch (const ServiceDown& e) {
            return std::string(e.what());
        }
    }

    int serviceCalls() const { return service_.calls; }

private:
    long long now_ = 0;
    PretendService service_;
    InstrumentCache cache_{service_, [this] { return now_; }};
};
