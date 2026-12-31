// stage: 1
// Links every good to another one and walks up the whole way each time. The way can become very long.
#include <numeric>
#include <string>
#include <unordered_map>
#include <vector>

class SwapBook {
public:
    bool learn(int countA, const std::string& a, int countB, const std::string& b) {
        nodes.try_emplace(a, Node{a, 1, 1});
        nodes.try_emplace(b, Node{b, 1, 1});
        const Node fromA = top(a), fromB = top(b);
        if (fromA.parent == fromB.parent) {
            const auto known = compare(a, b);
            return known[0] * countB == known[1] * countA;
        }
        // top of a -> a -> b -> top of b
        Node link = times({"", fromA.y, fromA.x}, countA, countB);
        link = times(link, fromB.x, fromB.y);
        link.parent = fromB.parent;
        nodes[fromA.parent] = link;
        return true;
    }

    std::vector<long long> compare(const std::string& a, const std::string& b) {
        if (!nodes.count(a) || !nodes.count(b)) return {};
        const Node fromA = top(a), fromB = top(b);
        if (fromA.parent != fromB.parent) return {};
        const Node rate = times(fromA, fromB.y, fromB.x);
        return {rate.x, rate.y};
    }

private:
    struct Node {
        std::string parent;
        long long x, y;  // x of this are worth y of the parent
    };

    static Node times(const Node& n, long long x, long long y) {
        const long long d = std::gcd(x, y);
        x = n.x * (x / d);
        y = n.y * (y / d);
        const long long e = std::gcd(x, y);
        return {n.parent, x / e, y / e};
    }

    Node top(const std::string& good) {
        Node result{good, 1, 1};
        while (true) {
            const Node& next = nodes.at(result.parent);
            if (next.parent == result.parent) return result;
            result = times(result, next.x, next.y);
            result.parent = next.parent;
        }
    }

    std::unordered_map<std::string, Node> nodes;
};
