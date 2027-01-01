#pragma once

#include <memory>
#include <string>
#include <unordered_map>

#include "condition.h"
#include "market.h"

using Conditions = std::unordered_map<std::string, std::unique_ptr<Condition>>;

/// Makes conditions from their texts.
class Reader {
public:
    Reader(const Market& market, const Conditions& known) : market_(market), known_(known) {}

    /// Null if the text uses a condition that does not exist.
    std::unique_ptr<Condition> read(const std::string& text) const;

private:
    const Market& market_;
    const Conditions& known_;
};
