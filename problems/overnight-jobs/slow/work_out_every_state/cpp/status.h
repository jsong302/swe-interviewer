#pragma once

#include <string>

#include "job.h"

inline constexpr int kStates = 5;

std::string nameOf(State state);

State stateOf(const Job& job);

/// Whether the last result still counts, given what has happened since.
bool isValid(const Job& job);
