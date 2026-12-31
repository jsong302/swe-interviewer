#include <array>
#include <map>
#include <optional>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

class VenueBook {
public:
    VenueBook() = default;
    VenueBook(const VenueBook&) = delete;  // orders point into firms_
    VenueBook& operator=(const VenueBook&) = delete;

    void add(long long id, const std::string& firm, const std::string& side, long long price, long long size) {
        Firm& owner = firms_[firm];
        owner.live.insert(id);
        const Order order{&owner, sideOf(side), price, size};
        orders_.emplace(id, order);
        change(order, size);
    }

    bool cancel(long long id) {
        const auto found = orders_.find(id);
        if (found == orders_.end()) return false;
        const Order order = found->second;
        orders_.erase(found);
        order.owner->live.erase(id);
        change(order, -order.size);
        return true;
    }

    int cancelFirm(const std::string& firm) {
        const auto found = firms_.find(firm);
        if (found == firms_.end()) return 0;
        const auto& live = found->second.live;
        const std::vector<long long> ids(live.begin(), live.end());  // a copy, because cancel() edits the set
        for (const long long id : ids) cancel(id);
        return static_cast<int>(ids.size());
    }

    std::vector<long long> best(const std::string& side) const {
        const Ladder& ladder = everyone_[sideOf(side)];
        const auto price = ladder.best();
        if (!price) return {};
        return {*price, ladder.sizeAt(*price)};
    }

    std::vector<long long> bestWithout(const std::string& side, const std::string& firm) const {
        const Side s = sideOf(side);
        std::optional<long long> price;
        for (const auto& [name, other] : firms_) {
            if (name == firm) continue;
            const auto offer = other.ladders[s].best();
            if (offer && (!price || isBetter(s, *offer, *price))) price = offer;
        }
        if (!price) return {};
        const auto found = firms_.find(firm);
        const long long own = found == firms_.end() ? 0 : found->second.ladders[s].sizeAt(*price);
        return {*price, everyone_[s].sizeAt(*price) - own};
    }

private:
    enum Side { Buy, Sell };

    static Side sideOf(const std::string& side) { return side == "B" ? Buy : Sell; }
    static bool isBetter(Side side, long long a, long long b) { return side == Buy ? a > b : a < b; }

    /** One side of the book: total size at each price that has any. */
    class Ladder {
    public:
        explicit Ladder(Side side) : side_(side) {}

        void change(long long price, long long delta) {
            const auto level = sizes_.try_emplace(price, 0).first;
            level->second += delta;
            if (level->second == 0) sizes_.erase(level);
        }

        std::optional<long long> best() const {
            if (sizes_.empty()) return std::nullopt;
            return side_ == Buy ? sizes_.rbegin()->first : sizes_.begin()->first;
        }

        long long sizeAt(long long price) const {
            const auto level = sizes_.find(price);
            return level == sizes_.end() ? 0 : level->second;
        }

    private:
        Side side_;
        std::map<long long, long long> sizes_;
    };

    using Ladders = std::array<Ladder, 2>;  // indexed by Side

    struct Firm {
        std::unordered_set<long long> live;  // ids of its waiting orders
        Ladders ladders{Ladder(Buy), Ladder(Sell)};
    };

    struct Order {
        Firm* owner;
        Side side;
        long long price;
        long long size;
    };

    void change(const Order& order, long long delta) {
        everyone_[order.side].change(order.price, delta);
        order.owner->ladders[order.side].change(order.price, delta);
    }

    std::unordered_map<long long, Order> orders_;
    std::unordered_map<std::string, Firm> firms_;  // its elements never move, so Order may point at them
    Ladders everyone_{Ladder(Buy), Ladder(Sell)};
};
