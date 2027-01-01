#include <algorithm>
#include <cstddef>
#include <functional>
#include <iterator>
#include <map>
#include <numeric>
#include <optional>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

struct DbError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

struct BankError : std::runtime_error {
    using std::runtime_error::runtime_error;
};

struct Trade {
    std::string id;
    long long qty;
    long long time;
};

struct AccountSize {
    std::string account;
    long long size;
};

struct Share {
    std::string account;
    long long units;
};

class Db {
public:
    virtual ~Db() = default;
    virtual std::vector<AccountSize> accountSizes() = 0;
    virtual std::vector<AccountSize> accountSizesAt(long long time) = 0;
    virtual std::vector<Share> shares(const std::string& tradeId) = 0;
    virtual void deleteShares(const std::string& tradeId) = 0;
    virtual void insertShare(const std::string& tradeId, const Share& share) = 0;
    virtual void inTransaction(const std::function<void()>& work) = 0;
};

class Bank {
public:
    virtual ~Bank() = default;
    virtual void send(const std::string& tradeId, const std::vector<Share>& shares) = 0;
};

inline void logInfo(const std::string&) {}

/** Shares out qty units by size. Units left over go one by one to the largest remainders. */
inline std::vector<Share> split(long long qty, const std::vector<AccountSize>& sizes) {
    long long total = 0;
    for (const AccountSize& s : sizes) total += s.size;
    std::vector<Share> shares;
    long long left = qty;
    for (const AccountSize& s : sizes) {
        shares.push_back({s.account, qty * s.size / total});
        left -= shares.back().units;
    }
    std::vector<std::size_t> order(sizes.size());
    std::iota(order.begin(), order.end(), std::size_t{0});
    std::stable_sort(order.begin(), order.end(), [&](std::size_t a, std::size_t b) {
        return qty * sizes[a].size % total > qty * sizes[b].size % total;
    });
    for (long long k = 0; k < left; k++) shares[order[k]].units++;
    return shares;
}

class SplitJob {
public:
    SplitJob(Db& db, Bank& bank) : db_(db), bank_(bank) {}

    void run(const Trade& trade) {
        const std::vector<Share> saved = db_.shares(trade.id);
        long long units = 0;
        for (const Share& share : saved) units += share.units;
        if (!saved.empty() && units == trade.qty) {
            logInfo("trade " + trade.id + " is already split");
            return;
        }
        const std::vector<Share> shares = split(trade.qty, db_.accountSizes());
        db_.deleteShares(trade.id);
        for (const Share& share : shares) {
            db_.insertShare(trade.id, share);
        }
        bank_.send(trade.id, shares);
    }

private:
    Db& db_;
    Bank& bank_;
};

// Everything below only drives the job with a pretend database and bank.
class PretendDb : public Db {
public:
    using Sizes = std::vector<AccountSize>;

    std::vector<AccountSize> accountSizes() override { return listed(sizes.rbegin()->second); }

    std::vector<AccountSize> accountSizesAt(long long time) override { return listed(std::prev(sizes.upper_bound(time))->second); }

    std::vector<Share> shares(const std::string& tradeId) override {
        const auto found = rows.find(tradeId);
        return found == rows.end() ? std::vector<Share>{} : found->second;
    }

    void deleteShares(const std::string& tradeId) override { rows.erase(tradeId); }

    void insertShare(const std::string& tradeId, const Share& share) override {
        if (insertsLeft && (*insertsLeft)-- == 0) {
            insertsLeft.reset();
            throw DbError("connection lost");
        }
        rows[tradeId].push_back(share);
    }

    void inTransaction(const std::function<void()>& work) override {
        const auto before = rows;
        try {
            work();
        } catch (const DbError&) {
            rows = before;
            throw;
        }
    }

    std::map<long long, Sizes> sizes;  // by the time from which they are valid
    std::map<std::string, std::vector<Share>> rows;
    std::optional<int> insertsLeft;
    bool turned = false;

private:
    Sizes listed(Sizes from) const {
        if (turned) std::reverse(from.begin(), from.end());
        return from;
    }
};

class PretendBank : public Bank {
public:
    void send(const std::string& tradeId, const std::vector<Share>& shares) override {
        if (failures > 0) {
            failures--;
            throw BankError("no answer");
        }
        known[tradeId] = shares;
    }

    std::map<std::string, std::vector<Share>> known;
    int failures = 0;
};

class SplitScript {
public:
    SplitScript(const std::vector<std::string>& accounts, const std::vector<long long>& sizes) : accounts_(accounts) {
        for (std::size_t i = 0; i < accounts.size(); i++) db_.sizes[0].push_back({accounts[i], sizes[i]});
    }

    std::string run(const std::string& tradeId, long long qty) {
        now_++;
        const long long time = times_.try_emplace(tradeId, now_).first->second;
        try {
            job_.run(Trade{tradeId, qty, time});
            first_.try_emplace({tradeId, qty}, saved(tradeId));
            return "ok";
        } catch (const DbError&) {
            return "failed";
        } catch (const BankError&) {
            return "failed";
        }
    }

    void resize(const std::string& account, long long size) {
        PretendDb::Sizes next = db_.sizes.rbegin()->second;
        for (AccountSize& s : next) {
            if (s.account == account) s.size = size;
        }
        db_.sizes[++now_] = next;
    }

    void turnRows() { db_.turned = !db_.turned; }

    void loseDbAfter(int inserts) { db_.insertsLeft = inserts; }

    void loseBank(int times) { bank_.failures = times; }

    std::vector<long long> saved(const std::string& tradeId) { return units(db_.shares(tradeId)); }

    bool sameAsFirst(const std::string& tradeId, long long qty) { return saved(tradeId) == first_.at({tradeId, qty}); }

    std::vector<long long> atBank(const std::string& tradeId) { return units(bank_.known[tradeId]); }

private:
    std::vector<long long> units(const std::vector<Share>& shares) const {
        std::vector<long long> out;
        for (const std::string& name : accounts_) {
            for (const Share& share : shares) {
                if (share.account == name) out.push_back(share.units);
            }
        }
        return out;
    }

    const std::vector<std::string> accounts_;
    PretendDb db_;
    PretendBank bank_;
    SplitJob job_{db_, bank_};
    std::map<std::string, long long> times_;
    std::map<std::pair<std::string, long long>, std::vector<long long>> first_;  // what was saved the first time
    long long now_ = 0;
};
