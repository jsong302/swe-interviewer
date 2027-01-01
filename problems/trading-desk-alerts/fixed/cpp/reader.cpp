#include "reader.h"

#include <sstream>
#include <vector>

#include "group.h"
#include "level.h"
#include "opposite.h"

std::unique_ptr<Form> Reader::read(const std::string& text, int number) const {
    std::istringstream words(text);
    std::string kind;
    words >> kind;
    if (kind == "all" || kind == "any" || kind == "not") {
        std::vector<Condition*> parts;
        for (std::string name; words >> name;) {
            const auto found = known_.find(name);
            if (found == known_.end() || found->second.number >= number) {
                return nullptr;
            }
            parts.push_back(&found->second);
        }
        if (kind == "not") {
            return std::make_unique<Opposite>(*parts.front());
        }
        return std::make_unique<Group>(parts, kind == "any" ? Truth::True : Truth::False);
    }
    std::string symbol, direction;
    long long limit = 0;
    words >> symbol >> direction >> limit;
    const What what = kind == "price" ? What::Price : kind == "position" ? What::Position : What::Open;
    return std::make_unique<Level>(market_.ladder(what, symbol), direction == "above", limit);
}
