// stage: 3
#include <map>
#include <memory>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

class MessageRouter {
public:
    using LastMessage = std::pair<std::string, std::string>;  // topic, message

    void subscribe(const std::string& program, const std::string& pattern) {
        make(patterns_, pattern).programs.insert(program);
    }

    bool unsubscribe(const std::string& program, const std::string& pattern) {
        return remove(patterns_, levels(pattern), 0, program);
    }

    std::vector<std::string> publish(const std::string& topic, const std::string& message) {
        make(topics_, topic).last = message;
        std::set<std::string> found;
        collectPrograms(patterns_, levels(topic), 0, found);
        return {found.begin(), found.end()};
    }

    std::vector<LastMessage> subscribeWithLast(const std::string& program, const std::string& pattern) {
        subscribe(program, pattern);
        std::vector<LastMessage> found;
        collectTopics(topics_, levels(pattern), 0, "", found);
        return found;
    }

private:
    /** One step of a dotted name. The children are the levels that may follow. */
    struct Node {
        std::map<std::string, std::unique_ptr<Node>> children;  // in order, so that topics are found in order
        std::set<std::string> programs;                         // those that subscribed to the pattern that ends here
        std::optional<std::string> last;                        // last message of the topic that ends here

        const Node* child(const std::string& level) const {
            const auto found = children.find(level);
            return found == children.end() ? nullptr : found->second.get();
        }
    };

    static std::vector<std::string> levels(const std::string& name) {
        std::vector<std::string> out;
        std::size_t start = 0;
        for (std::size_t dot; (dot = name.find('.', start)) != std::string::npos; start = dot + 1) {
            out.push_back(name.substr(start, dot - start));
        }
        out.push_back(name.substr(start));
        return out;
    }

    /** The node where a dotted name ends, made if it is not there yet. */
    static Node& make(Node& root, const std::string& name) {
        Node* node = &root;
        for (const std::string& level : levels(name)) {
            auto& next = node->children[level];
            if (!next) next = std::make_unique<Node>();
            node = next.get();
        }
        return *node;
    }

    static bool remove(Node& node, const std::vector<std::string>& pattern, std::size_t depth, const std::string& program) {
        if (depth == pattern.size()) return node.programs.erase(program) > 0;
        const auto found = node.children.find(pattern[depth]);
        if (found == node.children.end()) return false;
        Node& child = *found->second;
        if (!remove(child, pattern, depth + 1, program)) return false;
        if (child.children.empty() && child.programs.empty()) node.children.erase(found);
        return true;
    }

    static void collectPrograms(const Node& node, const std::vector<std::string>& topic, std::size_t depth, std::set<std::string>& found) {
        if (depth == topic.size()) {
            found.insert(node.programs.begin(), node.programs.end());
            return;
        }
        if (const Node* rest = node.child(">")) found.insert(rest->programs.begin(), rest->programs.end());
        if (const Node* same = node.child(topic[depth])) collectPrograms(*same, topic, depth + 1, found);
        if (const Node* any = node.child("*")) collectPrograms(*any, topic, depth + 1, found);
    }

    /** `name` is the topic of this node. */
    static void collectTopics(const Node& node, const std::vector<std::string>& pattern, std::size_t depth, const std::string& name,
                              std::vector<LastMessage>& found) {
        if (depth == pattern.size()) {
            if (node.last && node.children.empty()) found.emplace_back(name, *node.last);
            return;
        }
        const std::string& level = pattern[depth];
        const std::string start = depth == 0 ? "" : name + ".";
        if (level == ">") {
            for (const auto& [key, child] : node.children) collectAll(*child, start + key, found);
        } else if (level == "*") {
            for (const auto& [key, child] : node.children) collectTopics(*child, pattern, depth + 1, start + key, found);
        } else if (const Node* child = node.child(level)) {
            collectTopics(*child, pattern, depth + 1, start + level, found);
        }
    }

    static void collectAll(const Node& node, const std::string& name, std::vector<LastMessage>& found) {
        if (node.last) found.emplace_back(name, *node.last);
        for (const auto& [key, child] : node.children) collectAll(*child, name + "." + key, found);
    }

    Node patterns_;  // "*" and ">" are stored like any other level
    Node topics_;
};
