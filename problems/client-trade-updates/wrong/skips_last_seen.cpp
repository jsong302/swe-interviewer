// stage: 1
#include <algorithm>
#include <cstddef>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <tuple>
#include <vector>

using Row = std::tuple<std::string, long long, long long, std::map<std::string, long long>>;

/** What happened in one symbol since a client was last told about it. */
class Update {
public:
    Update(const std::string& symbol, long long price, const std::string& venue, long long qty) : symbol_(symbol) {
        add(price, venue, qty);
    }

    void add(long long price, const std::string& venue, long long qty) {
        last_ = price;
        volume_ += qty;
        venues_[venue] += qty;
    }

    const std::string& symbol() const { return symbol_; }

    Row row() const { return {symbol_, last_, volume_, venues_}; }

private:
    std::string symbol_;
    long long last_ = 0;
    long long volume_ = 0;
    std::map<std::string, long long> venues_;
};

struct Client {
    std::set<std::string> symbols;
    std::vector<std::shared_ptr<Update>> waiting;  // in the order they started waiting
};

class TradeFeed {
public:
    void subscribe(const std::string& name, const std::string& symbol) { clients_[name].symbols.insert(symbol); }

    void unsubscribe(const std::string& name, const std::string& symbol) {
        const auto found = clients_.find(name);
        if (found == clients_.end()) return;
        Client& client = found->second;
        client.symbols.erase(symbol);
        std::erase_if(client.waiting, [&](const auto& update) { return update->symbol() == symbol; });
    }

    void onTrade(const std::string& symbol, long long price, const std::string& venue, long long qty) {
        const auto update = std::make_shared<Update>(symbol, price, venue, qty);
        const Update* done = nullptr;
        for (auto& [name, client] : clients_) {
            if (!client.symbols.contains(symbol)) continue;
            const auto waiting = std::find_if(client.waiting.begin(), client.waiting.end(),
                                              [&](const auto& other) { return other->symbol() == symbol; });
            if (waiting == client.waiting.end()) {
                client.waiting.push_back(update);
            } else if (waiting->get() != done) {
                (*waiting)->add(price, venue, qty);
                done = waiting->get();
            }
        }
    }

    std::vector<Row> poll(const std::string& name, int limit) {
        std::vector<Row> rows;
        const auto found = clients_.find(name);
        if (found == clients_.end()) return rows;
        auto& waiting = found->second.waiting;
        const auto end = waiting.begin() + std::min(static_cast<std::ptrdiff_t>(limit), std::ssize(waiting));
        for (auto it = waiting.begin(); it != end; ++it) rows.push_back((*it)->row());
        waiting.erase(waiting.begin(), end);
        return rows;
    }

private:
    std::map<std::string, Client> clients_;
};
