// stage: 1
// A refused statement still changes one of the goods.
#include <memory>
#include <numeric>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

class SwapBook {
public:
    bool learn(int countA, const std::string& a, int countB, const std::string& b) {
        Good& first = findOrAdd(a);
        Good& second = findOrAdd(b);
        const Rate stated = lowestTerms(countA, countB);
        if (first.group == second.group) {
            const bool agrees = between(first, second) == stated;
            if (!agrees) first.toYardstick = chain(stated, second.toYardstick);
            return agrees;
        }

        if (first.group->size() >= second.group->size()) join(first, stated, second);
        else join(second, reversed(stated), first);
        return true;
    }

    std::vector<long long> compare(const std::string& a, const std::string& b) const {
        const auto first = goods_.find(a), second = goods_.find(b);
        if (first == goods_.end() || second == goods_.end() || first->second.group != second->second.group) return {};
        const Rate rate = between(first->second, second->second);
        return {rate.from, rate.to};
    }

private:
    struct Rate {  // `from` of one good are worth `to` of another, in lowest terms
        long long from = 1, to = 1;
        bool operator==(const Rate&) const = default;
    };

    struct Good {
        std::shared_ptr<std::vector<Good*>> group;  // all goods it can be compared with, itself included
        Rate toYardstick;                           // every group has one common yardstick
    };

    static Rate lowestTerms(long long from, long long to) {
        const long long d = std::gcd(from, to);
        return {from / d, to / d};
    }

    static Rate reversed(const Rate& rate) { return {rate.to, rate.from}; }

    // From A to M, and from M to B. The result leads from A to B.
    static Rate chain(const Rate& first, const Rate& second) {
        return lowestTerms(first.from * second.from, first.to * second.to);
    }

    static Rate between(const Good& a, const Good& b) { return chain(a.toYardstick, reversed(b.toYardstick)); }

    Good& findOrAdd(const std::string& name) {
        Good& good = goods_[name];  // an unordered_map never moves its values, so pointers to them stay valid
        if (!good.group) good.group = std::make_shared<std::vector<Good*>>(1, &good);
        return good;
    }

    // Moves the smaller group to the yardstick of the larger one.
    static void join(Good& large, const Rate& largeToSmall, Good& small) {
        const Rate oldToNew = chain(chain(reversed(small.toYardstick), reversed(largeToSmall)), large.toYardstick);
        const auto moving = small.group;  // keeps the list alive while its goods leave it
        for (Good* good : *moving) {
            good->toYardstick = chain(good->toYardstick, oldToNew);
            good->group = large.group;
            large.group->push_back(good);
        }
    }

    std::unordered_map<std::string, Good> goods_;
};
