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

class InstrumentCache {
public:
    InstrumentCache(ReferenceService& service, Clock clock) : service_(service), clock_(std::move(clock)) {}

    std::optional<Instrument> get(const std::string& symbol) {
        Slot& slot = slotFor(symbol);
        const std::lock_guard lock(slot.mutex);  // only threads that want this symbol wait for its load
        const long long now = clock_();
        if (slot.loaded && now < slot.reloadAt) return slot.instrument;
        try {
            slot.instrument = service_.load(symbol);
            slot.loaded = true;
            slot.reloadAt = now + kMaxAgeMs;
        } catch (const ServiceDown&) {
            if (!slot.loaded) throw;
            slot.reloadAt = now + kRetryMs;
        }
        return slot.instrument;
    }

private:
    struct Slot {
        std::mutex mutex;
        bool loaded = false;
        std::optional<Instrument> instrument;  // empty when the service does not know the symbol
        long long reloadAt = 0;
    };

    /** Slots are never removed, and a map does not move its values, so the reference stays good. */
    Slot& slotFor(const std::string& symbol) {
        const std::lock_guard lock(mutex_);
        return slots_[symbol];
    }

    static constexpr long long kMaxAgeMs = 60'000;
    static constexpr long long kRetryMs = 1'000;
    ReferenceService& service_;
    Clock clock_;
    std::mutex mutex_;  // guards slots_ itself, never held during a load
    std::unordered_map<std::string, Slot> slots_;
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
