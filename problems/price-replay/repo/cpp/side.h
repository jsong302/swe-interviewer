#pragma once

#include <string>

/// The side of an order.
enum class Side { Buy, Sell };

inline constexpr Side kSides[] = {Side::Buy, Side::Sell};

inline Side sideOf(const std::string& text) { return text == "buy" ? Side::Buy : Side::Sell; }

inline constexpr int signOf(Side side) { return side == Side::Buy ? 1 : -1; }
