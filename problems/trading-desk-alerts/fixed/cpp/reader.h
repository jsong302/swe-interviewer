#pragma once

#include <memory>
#include <string>
#include <unordered_map>

#include "condition.h"
#include "market.h"

using Conditions = std::unordered_map<std::string, Condition>;

/// Reads the texts of conditions.
class Reader {
public:
    Reader(Market& market, Conditions& known) : market_(market), known_(known) {}

    /// Null if the condition with this number may not use one that the text names.
    std::unique_ptr<Form> read(const std::string& text, int number) const;

private:
    Market& market_;
    Conditions& known_;
};
