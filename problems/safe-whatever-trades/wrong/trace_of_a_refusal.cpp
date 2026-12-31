// stage: 2
#include <algorithm>
#include <string>
#include <unordered_map>
#include <vector>

/** A symbol is treated as a group that holds only itself, so there is one kind of limit. */
class LimitCheck {
public:
    using Amounts = std::unordered_map<std::string, long long>;

    LimitCheck(const Amounts& limits, const Amounts& positions) {
        for (const auto& [name, limit] : limits) {
            const auto held = positions.find(name);
            symbols_[name].exposure.position = held == positions.end() ? 0 : held->second;
            addGroup(name, {name}, limit);
        }
    }
    LimitCheck(const LimitCheck&) = delete;  // symbols and orders hold pointers into this object
    LimitCheck& operator=(const LimitCheck&) = delete;

    void addGroup(const std::string& name, const std::vector<std::string>& members, long long limit) {
        Group& group = groups_[name];
        group.limit = limit;
        for (const std::string& member : members) {
            Symbol& symbol = symbols_.at(member);
            group.worst += symbol.exposure.worst();
            symbol.groups.push_back(&group);
        }
    }

    bool send(long long id, const std::string& name, const std::string& side, long long size) {
        Symbol& symbol = symbols_.at(name);
        const bool buy = side == "B";
        const Exposure after = symbol.exposure.withOrder(buy, size);
        const long long rise = after.worst() - symbol.exposure.worst();
        if (rise > 0) {
            for (Group* group : symbol.groups) {
                if (group->worst + rise > group->limit) return false;
                group->worst += rise;
            }
            for (Group* group : symbol.groups) group->worst -= rise;
        }
        open_[id] = {&symbol, buy, size};
        symbol.set(after);
        return true;
    }

    long long worst(const std::string& name) const { return groups_.at(name).worst; }

    void fill(long long id, long long size) {
        const auto found = open_.find(id);
        if (found == open_.end()) return;
        Order& order = found->second;
        order.symbol->set(order.symbol->exposure.withTrade(order.buy, size));
        order.left -= size;
        if (order.left == 0) open_.erase(found);
    }

    void cancel(long long id) {
        const auto found = open_.find(id);
        if (found == open_.end()) return;
        const Order& order = found->second;
        order.symbol->set(order.symbol->exposure.withOrder(order.buy, -order.left));
        open_.erase(found);
    }

    void setLimit(const std::string& name, long long limit) { groups_.at(name).limit = limit; }

private:
    /** Our position in one symbol, and what may still trade on each side. */
    struct Exposure {
        long long position = 0;
        long long buys = 0;
        long long sells = 0;

        /** All buys and no sells trade, or the other way round. No other mix ends further from 0. */
        long long worst() const { return std::max(position + buys, sells - position); }

        /** After an order of this size opens. A negative size takes it back. */
        Exposure withOrder(bool buy, long long size) const {
            return buy ? Exposure{position, buys + size, sells} : Exposure{position, buys, sells + size};
        }

        Exposure withTrade(bool buy, long long size) const {
            Exposure after = withOrder(buy, -size);
            after.position += buy ? size : -size;
            return after;
        }
    };

    /** A limit on the total of one or more symbols. */
    struct Group {
        long long limit = 0;
        long long worst = 0;
    };

    struct Symbol {
        Exposure exposure;
        std::vector<Group*> groups;  // its own limit first

        /** The only place where an exposure changes, so every total moves with it. */
        void set(const Exposure& after) {
            const long long rise = after.worst() - exposure.worst();
            exposure = after;
            for (Group* group : groups) group->worst += rise;
        }
    };

    struct Order {
        Symbol* symbol;
        bool buy;
        long long left;
    };

    // Elements of an unordered_map never move, so pointers to them stay valid.
    std::unordered_map<std::string, Symbol> symbols_;
    std::unordered_map<std::string, Group> groups_;  // by the name of a symbol or a group
    std::unordered_map<long long, Order> open_;
};
