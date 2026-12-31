#include "catalog.h"

bool Catalog::add(const std::string& id, const std::optional<std::string>& parent, long long start) {
    const Item* above = parent ? findItem(*parent) : nullptr;
    if (byId_.contains(id) || (parent && above == nullptr)) {
        return false;
    }
    byId_[id] = &items_.emplace_back(id, above, start);
    return true;
}

bool Catalog::end(const std::string& id, std::optional<long long> time) {
    Item* item = findItem(id);
    if (item == nullptr) {
        return false;
    }
    item->lifetime.endAt(time);
    return true;
}

bool Catalog::load(const std::string& id, const std::string& field, long long time,
                   const std::optional<std::string>& value, int revision) {
    Item* item = findItem(id);
    if (item == nullptr || !item->history(field).load({time, value, revision})) {
        return false;
    }
    resolver_.changed(*item, field);
    return true;
}

bool Catalog::withdraw(const std::string& id, const std::string& field, long long time, int revision) {
    Item* item = findItem(id);
    if (item == nullptr || !item->history(field).withdraw(time, revision)) {
        return false;
    }
    resolver_.changed(*item, field);
    return true;
}

std::optional<std::string> Catalog::value(const std::string& id, const std::string& field, long long time) {
    const Item* item = findItem(id);
    return item == nullptr ? std::nullopt : resolver_.value(*item, field, time);
}

std::map<std::string, std::string> Catalog::facts(const std::string& id, long long time) {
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
