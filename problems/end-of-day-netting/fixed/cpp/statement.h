#pragma once

#include <string>
#include <vector>

#include "day_ledger.h"

/// The daily statement that a member receives.
std::vector<std::string> statement_lines(const DayLedger& ledger, const std::string& member);
