#include <map>
#include <optional>
#include <stdexcept>
#include <string>
#include <utility>

struct StoreDown : std::runtime_error {
    using std::runtime_error::runtime_error;
};

class Store {
public:
    virtual ~Store() = default;
    virtual std::optional<long long> get(const std::string& key) = 0;
    virtual void set(const std::string& key, long long value) = 0;
    /** One step. keepSeconds counts from the moment the key is created. */
    virtual long long add(const std::string& key, long long amount, int keepSeconds, int waitMs) = 0;
};

inline void logInfo(const std::string&) {}

struct Account {
    std::string id;
};

struct Request {
    std::string apiKey;
    std::string clientName;
};

struct Response {
    int status;
    std::string body;
};

class Service {
public:
    std::string answer(const Account&, const Request&) const { return "fine"; }
};

/** At most perMinute calls for each client in one minute of the clock. */
class SharedLimit {
public:
    SharedLimit(Store& store, long long perMinute) : store_(store), perMinute_(perMinute) {}

    bool allow(const std::string& client, long long now) {
        const std::string key = "calls:" + client + ":" + std::to_string(now / 60'000);
        try {
            return store_.add(key, 1, 120, 20) <= perMinute_;
        } catch (const StoreDown& e) {
            logInfo(std::string("the limit is not checked: ") + e.what());
            return true;
        }
    }

private:
    Store& store_;
    const long long perMinute_;
};

class Api {
public:
    Api(std::map<std::string, Account> accounts, SharedLimit limit) : accounts_(std::move(accounts)), limit_(limit) {}

    Response handle(const Request& request, long long now) {
        const auto account = accounts_.find(request.apiKey);
        if (account == accounts_.end()) return {401, "unknown key"};
        if (!limit_.allow(account->second.id, now)) {
            logInfo("refused a call of " + account->second.id);
            return {429, "too many calls"};
        }
        return {200, service_.answer(account->second, request)};
    }

private:
    const std::map<std::string, Account> accounts_;
    SharedLimit limit_;
    Service service_;
};

// Everything below only drives the program with a pretend store.
class PretendStore : public Store {
public:
    void check() {
        if (down) throw StoreDown("no answer");
        std::erase_if(values_, [this](const auto& entry) { return entry.second.end && *entry.second.end <= now; });
    }

    std::optional<long long> get(const std::string& key) override {
        check();
        const auto found = values_.find(key);
        if (found == values_.end()) return std::nullopt;
        return found->second.value;
    }

    void set(const std::string& key, long long value) override {
        check();
        values_[key].value = value;
    }

    long long add(const std::string& key, long long amount, int keepSeconds, int) override {
        check();
        const auto found = values_.try_emplace(key, Entry{0, now + keepSeconds * 1000LL}).first;
        return found->second.value += amount;
    }

    int size() const { return static_cast<int>(values_.size()); }

    long long now = 0;
    bool down = false;

private:
    struct Entry {
        long long value = 0;
        std::optional<long long> end{};
    };

    std::map<std::string, Entry> values_;
};

class ApiScript {
public:
    explicit ApiScript(long long perMinute)
        : api_({{"key1", Account{"a1"}}, {"key2", Account{"a2"}}}, SharedLimit(store_, perMinute)) {}

    int call(const std::string& apiKey, const std::string& clientName, long long now) {
        store_.now = now;
        try {
            return api_.handle(Request{apiKey, clientName}, now).status;
        } catch (const StoreDown&) {
            return 500;
        }
    }

    void storeDown(bool down) { store_.down = down; }

    int keysAt(long long now) {
        store_.now = now;
        store_.check();
        return store_.size();
    }

private:
    PretendStore store_;
    Api api_;
};
