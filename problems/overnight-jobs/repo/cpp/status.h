#pragma once

#include <string>

#include "job.h"

enum class State { Waiting, Ready, Running, Done, Failed };

inline constexpr int kStates = 5;

std::string nameOf(State state);

State stateOf(const Job& job);

/// Whether the last result still counts, given what has happened since.
bool isValid(const Job& job);
