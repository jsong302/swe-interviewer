// stage: 1
// std::sort may put links of the same price in any order.
#include <algorithm>
#include <array>
#include <numeric>
#include <optional>
#include <utility>
#include <vector>

namespace {

struct Link {
    int price, number, a, b;
};

/** The total price, and the numbers rented in increasing order. */
struct Plan {
    long long total = 0;
    std::vector<int> rented;
};

/** Which sites can already reach each other. */
class Groups {
public:
    explicit Groups(int sites) : count_(sites), parent_(sites), size_(sites, 1) {
        std::iota(parent_.begin(), parent_.end(), 0);
    }

    /** Joins the groups of two sites. False if they were in the same group. */
    bool join(int a, int b) {
        a = top(a);
        b = top(b);
        if (a == b) return false;
        if (size_[a] < size_[b]) std::swap(a, b);
        parent_[b] = a;
        size_[a] += size_[b];
        --count_;
        return true;
    }

    int count() const { return count_; }

private:
    int top(int site) {
        while (parent_[site] != site) site = parent_[site] = parent_[parent_[site]];
        return site;
    }

    int count_;
    std::vector<int> parent_, size_;
};

void cheapestFirst(std::vector<Link>& links) {
    std::sort(links.begin(), links.end(),
              [](const Link& x, const Link& y) { return x.price < y.price; });
}

/** The cheapest plan that joins all sites, if there is one. The links are in order of price. */
std::optional<Plan> cheapest(int sites, const std::vector<std::array<int, 2>>& existing, const std::vector<Link>& links) {
    Groups groups(sites);
    for (const auto& [a, b] : existing) groups.join(a, b);
    Plan plan;
    for (const Link& link : links) {
        if (groups.join(link.a, link.b)) {
            plan.total += link.price;
            plan.rented.push_back(link.number);
        }
    }
    if (groups.count() > 1) return std::nullopt;
    std::sort(plan.rented.begin(), plan.rented.end());
    return plan;
}

}  // namespace

std::vector<long long> joinSites(int sites, const std::vector<std::array<int, 2>>& existing,
                                 const std::vector<std::array<int, 3>>& offers, const std::vector<int>& ports) {
    std::vector<Link> links;
    links.reserve(offers.size() + ports.size());
    for (const auto& [a, b, price] : offers) links.push_back({price, static_cast<int>(links.size()), a, b});
    cheapestFirst(links);
    std::optional<Plan> best = cheapest(sites, existing, links);

    const int carrier = sites;  // the carrier counts as one more site, and a port is a link to it
    const int offered = static_cast<int>(offers.size());
    for (int site = 0; site < sites; ++site)
        if (ports[site] > 0) links.push_back({ports[site], offered + site, site, carrier});
    cheapestFirst(links);
    std::optional<Plan> withCarrier = cheapest(sites + 1, existing, links);

    // At equal prices the plan without ports has the smaller list.
    if (!best || (withCarrier && withCarrier->total < best->total)) best = std::move(withCarrier);
    if (!best) return {};
    std::vector<long long> answer{best->total};
    answer.insert(answer.end(), best->rented.begin(), best->rented.end());
    return answer;
}
