// stage: 1
// A priority_queue gives the largest first unless told otherwise, so the last node in line decides first.
#include <array>
#include <cstddef>
#include <cstdlib>
#include <queue>
#include <utility>
#include <vector>

namespace {

struct Reader {
    int node;
    int weight;
};

struct Node {
    long long threshold;
    long long value = 0;  // always up to date with what the sources have published
    long long published = 0;
    int rank = 0;  // place in an order where every node comes after its sources
    std::vector<Reader> readers = {};
};

/// Every node, each one after all the nodes that feed it.
std::vector<int> sourcesFirst(const std::vector<Node>& nodes) {
    std::vector<int> waitingFor(nodes.size());
    for (const Node& node : nodes)
        for (const Reader& reader : node.readers) ++waitingFor[reader.node];

    std::vector<int> order;
    order.reserve(nodes.size());
    for (std::size_t node = 0; node < nodes.size(); ++node)
        if (waitingFor[node] == 0) order.push_back(static_cast<int>(node));
    for (std::size_t place = 0; place < order.size(); ++place)  // grows while we walk it
        for (const Reader& reader : nodes[order[place]].readers)
            if (--waitingFor[reader.node] == 0) order.push_back(reader.node);
    return order;
}

}  // namespace

std::vector<long long> settle(const std::vector<long long>& thresholds, const std::vector<std::array<int, 3>>& links,
                              const std::vector<std::pair<int, long long>>& updates) {
    std::vector<Node> nodes;
    nodes.reserve(thresholds.size());
    for (const long long threshold : thresholds) nodes.push_back({.threshold = threshold});
    for (const auto& [from, to, weight] : links) nodes[from].readers.push_back({to, weight});

    const std::vector<int> order = sourcesFirst(nodes);
    for (std::size_t place = 0; place < order.size(); ++place) nodes[order[place]].rank = static_cast<int>(place);

    std::priority_queue<int> toDecide;
    for (const auto& [input, newValue] : updates) {
        nodes[input].value = newValue;
        toDecide.push(nodes[input].rank);
        while (!toDecide.empty()) {
            Node& node = nodes[order[toDecide.top()]];
            toDecide.pop();
            const long long change = node.value - node.published;
            // A node may be queued twice. The second time its change is 0, below any threshold.
            if (std::abs(change) < node.threshold) continue;
            node.published = node.value;
            for (const auto& [reader, weight] : node.readers) {
                nodes[reader].value += weight * change;
                toDecide.push(nodes[reader].rank);
            }
        }
    }

    std::vector<long long> published;
    published.reserve(nodes.size());
    for (const Node& node : nodes) published.push_back(node.published);
    return published;
}
