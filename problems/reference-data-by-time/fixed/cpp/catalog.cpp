#include "catalog.h"

bool Catalog::add(const std::string& id, const std::optional<std::string>& parent, long long start) {
    const Item* above = parent ? findItem(*parent) : nullptr;
    if (byId_.contains(id) || (parent && above == nullptr)) {
        return false;
    }
    ++version_;
    byId_[id] = &items_.emplace_back(id, above, static_cast<int>(items_.size()), start, version_);
    return true;
}

bool Catalog::end(const std::string& id, std::optional<long long> time) {
    Item* item = findItem(id);
    if (item == nullptr) {
        return false;
    }
    item->lifetime.endAt(time, ++version_);
    return true;
}

bool Catalog::load(const std::string& id, const std::string& field, long long time,
                   const std::optional<std::string>& value, int revision) {
    if (!accept(id, field, {time, value, revision, version_ + 1})) {
        return false;
    }
    if (field == kSymbol && value) {
        symbols_.note(*value, *findItem(id));
    }
    return true;
}

bool Catalog::withdraw(const std::string& id, const std::string& field, long long time, int revision) {
    return accept(id, field, {time, std::nullopt, revision, version_ + 1, true});
}

std::optional<std::string> Catalog::value(const std::string& id, const std::string& field, long long time) const {
    const Item* item = findItem(id);
    return item == nullptr ? std::nullopt : resolver_.value(*item, field, time);
}

std::optional<std::string> Catalog::valueAtVersion(const std::string& id, const std::string& field, long long time,
                                                   int version) const {
    const Item* item = findItem(id);
    return item == nullptr ? std::nullopt : resolver_.valueAtVersion(*item, field, time, version);
}

std::map<std::string, std::string> Catalog::facts(const std::string& id, long long time) const {
    const Item* item = findItem(id);
    return item == nullptr ? std::map<std::string, std::string>{} : resolver_.facts(*item, time);
}

std::optional<std::string> Catalog::find(const std::string& symbol, long long time) const {
    const Item* item = symbols_.find(symbol, time);
    return item == nullptr ? std::nullopt : std::optional(item->id);
}

Item* Catalog::findItem(const std::string& id) const {
    const auto found = byId_.find(id);
    return found == byId_.end() ? nullptr : found->second;
}

bool Catalog::accept(const std::string& id, const std::string& field, const Fact& fact) {
    Item* item = findItem(id);
    if (item == nullptr || !item->history(field).accept(fact)) {
        return false;
    }
    version_ = fact.version;
    return true;
}
