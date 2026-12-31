// stage: 2
#include <optional>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

/** One layer of changes for each open transaction. A question looks through the layers. */
class KeyStore {
public:
    void set(const std::string& key, const std::string& value) { layers_.back()[key] = value; }

    std::optional<std::string> get(const std::string& key) const {
        for (auto layer = layers_.rbegin(); layer != layers_.rend(); ++layer) {
            const auto found = layer->find(key);
            if (found != layer->end()) return found->second;
        }
        return std::nullopt;
    }

    bool remove(const std::string& key) {
        if (!get(key)) return false;
        layers_.back()[key] = std::nullopt;
        return true;
    }

    void begin() { layers_.emplace_back(); }

    bool commit() {
        if (layers_.size() == 1) return false;
        const Layer changes = std::move(layers_.back());
        layers_.pop_back();
        for (const auto& [key, value] : changes) layers_.back()[key] = value;
        return true;
    }

    bool rollback() {
        if (layers_.size() == 1) return false;
        layers_.pop_back();
        return true;
    }

    int count(const std::string& value) const {
        Layer seen = layers_.front();
        for (const Layer& layer : layers_)
            for (const auto& [key, held] : layer) seen[key] = held;
        int holders = 0;
        for (const auto& [key, held] : seen) holders += held == value;
        return holders;
    }

private:
    using Layer = std::unordered_map<std::string, std::optional<std::string>>;  // nothing: removed in this layer

    std::vector<Layer> layers_ = std::vector<Layer>(1);
};
