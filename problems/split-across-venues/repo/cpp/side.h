#pragma once

#include <string>

/// The side of our own order.
enum class Side { Buy, Sell };

inline Side sideOf(const std::string& text) { return text == "buy" ? Side::Buy : Side::Sell; }

inline bool accepts(Side side, long long price, long long limit) {
    return side == Side::Buy ? price <= limit : price >= limit;
}

/// What one share costs a buyer, or brings a seller, in hundredths of a cent.
inline long long afterFee(Side side, long long price, long long fee) {
    return price * 100 + (side == Side::Buy ? fee : -fee);
}
